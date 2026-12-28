"""Train and evaluate all three Module 2 custom transformers:
- Encoder-only product classifier
- Decoder-only money scenario generator (with temperature, top-k, top-p tests)
- Encoder-decoder product terms summarizer
"""

import json
import re
from pathlib import Path
from typing import Dict, List

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from dataset_builder import PRODUCTS, build_dataset
from models import (
    BankingDecoderLM,
    BankingEncoderClassifier,
    BankingEncoderDecoderSummarizer,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CKPT_DIR = BASE_DIR / "checkpoints"

SPECIAL_TOKENS = {"<pad>": 0, "<bos>": 1, "<eos>": 2, "<unk>": 3}


def tokenize_words(text: str) -> List[str]:
    return re.findall(r"[a-zA-Z0-9₹]+|[.,!?;:]", text.lower())


class WordVocab:
    def __init__(self, texts: List[str]):
        self.stoi: Dict[str, int] = dict(SPECIAL_TOKENS)
        for t in texts:
            for tok in tokenize_words(t):
                if tok not in self.stoi:
                    self.stoi[tok] = len(self.stoi)
        self.itos = {i: s for s, i in self.stoi.items()}

    def encode(self, text: str, max_len: int = 48, add_bos: bool = False, add_eos: bool = False) -> List[int]:
        ids = [self.stoi.get(tok, SPECIAL_TOKENS["<unk>"]) for tok in tokenize_words(text)]
        if add_bos:
            ids = [SPECIAL_TOKENS["<bos>"]] + ids
        if add_eos:
            ids = ids + [SPECIAL_TOKENS["<eos>"]]
        ids = ids[:max_len]
        if len(ids) < max_len:
            ids += [SPECIAL_TOKENS["<pad>"]] * (max_len - len(ids))
        return ids

    def decode(self, ids: List[int]) -> str:
        words = []
        for idx in ids:
            tok = self.itos.get(int(idx), "")
            if tok in {"<pad>", "<bos>"}:
                continue
            if tok == "<eos>":
                break
            words.append(tok)
        return " ".join(words)

    def save(self, path: Path) -> None:
        path.write_text(json.dumps({"stoi": self.stoi}, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "WordVocab":
        obj = cls([])
        data = json.loads(path.read_text(encoding="utf-8"))
        obj.stoi = data["stoi"]
        obj.itos = {int(v): k for k, v in obj.stoi.items()}
        return obj


def train_all() -> dict:
    CKPT_DIR.mkdir(parents=True, exist_ok=True)
    if not (DATA_DIR / "train.json").exists():
        build_dataset(DATA_DIR)

    train_data = json.loads((DATA_DIR / "train.json").read_text(encoding="utf-8"))
    val_data = json.loads((DATA_DIR / "val.json").read_text(encoding="utf-8"))
    test_data = json.loads((DATA_DIR / "test.json").read_text(encoding="utf-8"))

    all_texts = []
    for item in train_data + val_data + test_data:
        all_texts.extend([item["query"], item["scenario"], item["summary"], item["terms_text"]])

    vocab = WordVocab(all_texts)
    vocab.save(CKPT_DIR / "vocab.json")
    vocab_size = len(vocab.stoi)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    # 1. Encoder-Only Classifier
    enc_model = BankingEncoderClassifier(vocab_size=vocab_size, num_classes=len(PRODUCTS)).to(device)
    enc_opt = torch.optim.AdamW(enc_model.parameters(), lr=3e-3)
    enc_loss_fn = nn.CrossEntropyLoss()

    def make_cls_loader(items, shuffle=False):
        x = torch.tensor([vocab.encode(i["query"], max_len=32) for i in items], dtype=torch.long)
        y = torch.tensor([PRODUCTS.index(i["product"]) for i in items], dtype=torch.long)
        return DataLoader(TensorDataset(x, y), batch_size=16, shuffle=shuffle)

    train_cls = make_cls_loader(train_data, shuffle=True)
    val_cls = make_cls_loader(val_data)
    test_cls = make_cls_loader(test_data)

    enc_history = []
    for epoch in range(1, 21):
        enc_model.train()
        t_loss = 0.0
        for xb, yb in train_cls:
            xb, yb = xb.to(device), yb.to(device)
            enc_opt.zero_grad()
            loss = enc_loss_fn(enc_model(xb), yb)
            loss.backward()
            enc_opt.step()
            t_loss += loss.item()
        enc_model.eval()
        v_loss = 0.0
        with torch.no_grad():
            for xb, yb in val_cls:
                xb, yb = xb.to(device), yb.to(device)
                v_loss += enc_loss_fn(enc_model(xb), yb).item()
        enc_history.append({"epoch": epoch, "train_loss": round(t_loss / len(train_cls), 4), "val_loss": round(v_loss / len(val_cls), 4)})

    correct, total = 0, 0
    enc_model.eval()
    with torch.no_grad():
        for xb, yb in test_cls:
            preds = enc_model(xb.to(device)).argmax(dim=-1).cpu()
            correct += int((preds == yb).sum().item())
            total += yb.size(0)
    enc_acc = round(correct / max(total, 1), 4)
    torch.save(enc_model.state_dict(), CKPT_DIR / "encoder_classifier.pt")

    # 2. Decoder-Only Scenario Generator
    dec_model = BankingDecoderLM(vocab_size=vocab_size).to(device)
    dec_opt = torch.optim.AdamW(dec_model.parameters(), lr=3e-3)
    dec_loss_fn = nn.CrossEntropyLoss(ignore_index=0)

    def make_lm_loader(items, shuffle=False):
        seqs = [vocab.encode(f"{i['product']} : {i['scenario']}", max_len=48, add_bos=True, add_eos=True) for i in items]
        t = torch.tensor(seqs, dtype=torch.long)
        return DataLoader(TensorDataset(t[:, :-1], t[:, 1:]), batch_size=16, shuffle=shuffle)

    train_lm = make_lm_loader(train_data, shuffle=True)
    val_lm = make_lm_loader(val_data)

    dec_history = []
    for epoch in range(1, 26):
        dec_model.train()
        t_loss = 0.0
        for xb, yb in train_lm:
            xb, yb = xb.to(device), yb.to(device)
            dec_opt.zero_grad()
            logits = dec_model(xb)
            loss = dec_loss_fn(logits.reshape(-1, vocab_size), yb.reshape(-1))
            loss.backward()
            dec_opt.step()
            t_loss += loss.item()
        dec_model.eval()
        v_loss = 0.0
        with torch.no_grad():
            for xb, yb in val_lm:
                xb, yb = xb.to(device), yb.to(device)
                logits = dec_model(xb)
                v_loss += dec_loss_fn(logits.reshape(-1, vocab_size), yb.reshape(-1)).item()
        dec_history.append({"epoch": epoch, "train_loss": round(t_loss / len(train_lm), 4), "val_loss": round(v_loss / len(val_lm), 4)})

    prompt_ids = torch.tensor([vocab.encode("upi_safety :", max_len=4, add_bos=True)[:3]], dtype=torch.long, device=device)
    sampling_tests = []
    for temp, tk, tp in [(0.5, 10, 0.8), (0.8, 20, 0.9), (1.1, 40, 0.95)]:
        out_ids = dec_model.generate(prompt_ids, max_new_tokens=20, temperature=temp, top_k=tk, top_p=tp)
        sampling_tests.append({
            "temperature": temp,
            "top_k": tk,
            "top_p": tp,
            "generated_text": vocab.decode(out_ids[0].tolist()),
        })
    torch.save(dec_model.state_dict(), CKPT_DIR / "decoder_lm.pt")

    # 3. Encoder-Decoder Summarizer
    s2s_model = BankingEncoderDecoderSummarizer(vocab_size=vocab_size).to(device)
    s2s_opt = torch.optim.AdamW(s2s_model.parameters(), lr=3e-3)
    s2s_loss_fn = nn.CrossEntropyLoss(ignore_index=0)

    def make_s2s_loader(items, shuffle=False):
        src = torch.tensor([vocab.encode(i["terms_text"], max_len=48) for i in items], dtype=torch.long)
        tgt = torch.tensor([vocab.encode(i["summary"], max_len=24, add_bos=True, add_eos=True) for i in items], dtype=torch.long)
        return DataLoader(TensorDataset(src, tgt), batch_size=16, shuffle=shuffle)

    train_s2s = make_s2s_loader(train_data, shuffle=True)
    val_s2s = make_s2s_loader(val_data)

    s2s_history = []
    for epoch in range(1, 26):
        s2s_model.train()
        t_loss = 0.0
        for sb, tb in train_s2s:
            sb, tb = sb.to(device), tb.to(device)
            s2s_opt.zero_grad()
            logits = s2s_model(sb, tb[:, :-1])
            loss = s2s_loss_fn(logits.reshape(-1, vocab_size), tb[:, 1:].reshape(-1))
            loss.backward()
            s2s_opt.step()
            t_loss += loss.item()
        s2s_model.eval()
        v_loss = 0.0
        with torch.no_grad():
            for sb, tb in val_s2s:
                sb, tb = sb.to(device), tb.to(device)
                logits = s2s_model(sb, tb[:, :-1])
                v_loss += s2s_loss_fn(logits.reshape(-1, vocab_size), tb[:, 1:].reshape(-1)).item()
        s2s_history.append({"epoch": epoch, "train_loss": round(t_loss / len(train_s2s), 4), "val_loss": round(v_loss / len(val_s2s), 4)})

    # Simple token-overlap ROUGE-1 proxy on test split
    overlap_scores = []
    for item in test_data[:10]:
        sb = torch.tensor([vocab.encode(item["terms_text"], max_len=48)], dtype=torch.long, device=device)
        pred_ids = s2s_model.summarize(sb)[0].tolist()
        pred_words = set(vocab.decode(pred_ids).split())
        ref_words = set(tokenize_words(item["summary"]))
        overlap_scores.append(len(pred_words & ref_words) / max(len(ref_words), 1))
    s2s_rouge1 = round(sum(overlap_scores) / max(len(overlap_scores), 1), 4)
    torch.save(s2s_model.state_dict(), CKPT_DIR / "encoder_decoder_summarizer.pt")

    report = {
        "device": str(device),
        "vocab_size": vocab_size,
        "encoder_only": {
            "final_train_loss": enc_history[-1]["train_loss"],
            "final_val_loss": enc_history[-1]["val_loss"],
            "test_accuracy": enc_acc,
            "history": enc_history[-5:],
        },
        "decoder_only": {
            "final_train_loss": dec_history[-1]["train_loss"],
            "final_val_loss": dec_history[-1]["val_loss"],
            "perplexity_proxy": round(float(torch.exp(torch.tensor(dec_history[-1]["val_loss"]))), 2),
            "sampling_tests": sampling_tests,
        },
        "encoder_decoder": {
            "final_train_loss": s2s_history[-1]["train_loss"],
            "final_val_loss": s2s_history[-1]["val_loss"],
            "test_token_overlap_f1": s2s_rouge1,
        },
    }
    (CKPT_DIR / "metrics_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Module 2 training complete:", json.dumps({k: v for k, v in report.items() if k != "encoder_only"}, indent=2))
    return report


if __name__ == "__main__":
    train_all()
