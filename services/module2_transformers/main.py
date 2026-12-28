"""Module 2 FastAPI Service: Custom Transformer Inference & Metrics."""

import json
import sys
from pathlib import Path

import torch
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.auth_deps import TokenUser, require_roles  # noqa: E402
from dataset_builder import PRODUCTS  # noqa: E402
from models import (  # noqa: E402
    BankingDecoderLM,
    BankingEncoderClassifier,
    BankingEncoderDecoderSummarizer,
)
from train_and_eval import CKPT_DIR, WordVocab, train_all  # noqa: E402

app = FastAPI(
    title="Money-Smart Module 2: Custom Transformers",
    description="Encoder-only classifier, Decoder-only scenario generator, Encoder-decoder summarizer.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALL_ROLES = require_roles(["learner", "trainer", "admin"])
_state = {}


def _ensure_loaded():
    if _state.get("loaded"):
        return
    if not (CKPT_DIR / "vocab.json").exists():
        train_all()
    vocab = WordVocab.load(CKPT_DIR / "vocab.json")
    vsize = len(vocab.stoi)

    enc = BankingEncoderClassifier(vocab_size=vsize, num_classes=len(PRODUCTS))
    enc.load_state_dict(torch.load(CKPT_DIR / "encoder_classifier.pt", map_location="cpu"))
    enc.eval()

    dec = BankingDecoderLM(vocab_size=vsize)
    dec.load_state_dict(torch.load(CKPT_DIR / "decoder_lm.pt", map_location="cpu"))
    dec.eval()

    s2s = BankingEncoderDecoderSummarizer(vocab_size=vsize)
    s2s.load_state_dict(torch.load(CKPT_DIR / "encoder_decoder_summarizer.pt", map_location="cpu"))
    s2s.eval()

    _state.update({"loaded": True, "vocab": vocab, "enc": enc, "dec": dec, "s2s": s2s})


class ClassifyRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=500)


class GenerateScenarioRequest(BaseModel):
    product: str = Field(default="upi_safety")
    temperature: float = Field(default=0.8, ge=0.1, le=2.0)
    top_k: int = Field(default=20, ge=1, le=100)
    top_p: float = Field(default=0.9, ge=0.1, le=1.0)


class SummarizeTermsRequest(BaseModel):
    terms_text: str = Field(..., min_length=10, max_length=2000)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "module2_transformers",
        "checkpoints_ready": (CKPT_DIR / "encoder_classifier.pt").exists(),
    }


@app.get("/api/m2/metrics")
async def get_metrics(user: TokenUser = Depends(ALL_ROLES)):
    _ensure_loaded()
    report_path = CKPT_DIR / "metrics_report.json"
    if not report_path.exists():
        raise HTTPException(status_code=404, detail="Metrics report not found.")
    return json.loads(report_path.read_text(encoding="utf-8"))


@app.post("/api/m2/classify")
async def classify_query(req: ClassifyRequest, user: TokenUser = Depends(ALL_ROLES)):
    _ensure_loaded()
    vocab: WordVocab = _state["vocab"]
    ids = torch.tensor([vocab.encode(req.query, max_len=32)], dtype=torch.long)
    with torch.no_grad():
        logits = _state["enc"](ids)
        probs = torch.softmax(logits, dim=-1)[0]
        idx = int(probs.argmax().item())
    return {
        "query": req.query,
        "predicted_product": PRODUCTS[idx],
        "confidence": round(float(probs[idx].item()), 4),
        "all_scores": {p: round(float(probs[i].item()), 4) for i, p in enumerate(PRODUCTS)},
    }


@app.post("/api/m2/generate-scenario")
async def generate_scenario(req: GenerateScenarioRequest, user: TokenUser = Depends(ALL_ROLES)):
    _ensure_loaded()
    vocab: WordVocab = _state["vocab"]
    prompt = f"{req.product} :"
    prompt_ids = torch.tensor([vocab.encode(prompt, max_len=4, add_bos=True)[:3]], dtype=torch.long)
    out = _state["dec"].generate(
        prompt_ids,
        max_new_tokens=24,
        temperature=req.temperature,
        top_k=req.top_k,
        top_p=req.top_p,
    )
    return {
        "product": req.product,
        "sampling": {"temperature": req.temperature, "top_k": req.top_k, "top_p": req.top_p},
        "scenario": vocab.decode(out[0].tolist()),
    }


@app.post("/api/m2/summarize-terms")
async def summarize_terms(req: SummarizeTermsRequest, user: TokenUser = Depends(ALL_ROLES)):
    _ensure_loaded()
    vocab: WordVocab = _state["vocab"]
    src = torch.tensor([vocab.encode(req.terms_text, max_len=48)], dtype=torch.long)
    out = _state["s2s"].summarize(src)
    return {
        "summary": vocab.decode(out[0].tolist()),
    }
