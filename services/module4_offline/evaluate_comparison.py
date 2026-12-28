"""Compare base Qwen2.5-1.5B-Instruct vs QLoRA fine-tuned adapter on 20 held-out cases."""

import json
import re
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

from build_qa_dataset import DATA_DIR

BASE_DIR = Path(__file__).resolve().parent
MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
ADAPTER_DIR = BASE_DIR / "m4_banking_adapter"


def _token_f1(pred: str, ref: str) -> float:
    p_toks = set(re.findall(r"[a-z0-9]+", pred.lower()))
    r_toks = set(re.findall(r"[a-z0-9]+", ref.lower()))
    if not p_toks or not r_toks:
        return 0.0
    common = len(p_toks & r_toks)
    prec = common / len(p_toks)
    rec = common / len(r_toks)
    return 0.0 if (prec + rec) == 0 else round(2 * prec * rec / (prec + rec), 4)


def _generate(model, tokenizer, inst: str, q: str) -> str:
    prompt = f"<|im_start|>system\n{inst}<|im_end|>\n<|im_start|>user\n{q}<|im_end|>\n<|im_start|>assistant\n"
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=96, do_sample=False)
    decoded = tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    return decoded.strip()


def evaluate():
    eval_cases = json.loads((DATA_DIR / "held_out_eval.json").read_text(encoding="utf-8"))
    bnb_config = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float32)

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    base_model = AutoModelForCausalLM.from_pretrained(MODEL_ID, quantization_config=bnb_config, device_map="auto")
    base_scores = []
    ft_scores = []
    comparisons = []

    for case in eval_cases:
        b_ans = _generate(base_model, tokenizer, case["instruction"], case["input"])
        base_scores.append(_token_f1(b_ans, case["reference_output"]))
        comparisons.append({"question": case["input"], "reference": case["reference_output"], "base_output": b_ans})

    if ADAPTER_DIR.exists():
        ft_model = PeftModel.from_pretrained(base_model, str(ADAPTER_DIR))
        for idx, case in enumerate(eval_cases):
            f_ans = _generate(ft_model, tokenizer, case["instruction"], case["input"])
            ft_scores.append(_token_f1(f_ans, case["reference_output"]))
            comparisons[idx]["finetuned_output"] = f_ans

    report = {
        "total_cases": len(eval_cases),
        "base_avg_f1": round(sum(base_scores) / len(base_scores), 4),
        "finetuned_avg_f1": round(sum(ft_scores) / len(ft_scores), 4) if ft_scores else None,
        "comparisons": comparisons[:5],
    }
    (BASE_DIR / "eval_comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "comparisons"}, indent=2))


if __name__ == "__main__":
    evaluate()
