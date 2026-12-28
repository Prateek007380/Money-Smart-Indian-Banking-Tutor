"""Module 4 FastAPI Service: Offline Digital-Literacy Camp Feedback (Ollama + QLoRA)."""

import json
import os
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.auth_deps import TokenUser, require_roles  # noqa: E402

load_dotenv(ROOT_DIR / ".env")

BASE_DIR = Path(__file__).resolve().parent
ADAPTER_DIR = BASE_DIR / "m4_banking_adapter"
EVAL_FILE = BASE_DIR / "eval_comparison.json"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "moneysmart-tutor:1.5b")
OLLAMA_FALLBACK_MODEL = os.getenv("OLLAMA_FALLBACK_MODEL", "qwen2.5:1.5b")

app = FastAPI(
    title="Money-Smart Module 4: Offline Camp Tutor",
    description="Offline Qwen2.5-1.5B-Instruct service via Ollama or QLoRA adapter for digital-literacy camps.",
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


class OfflineQuestionRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)


async def _check_ollama() -> tuple[bool, list[str]]:
    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            r = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            if r.status_code == 200:
                models = [m["name"] for m in r.json().get("models", [])]
                return True, models
    except Exception:
        pass
    return False, []


@app.get("/health")
async def health():
    ollama_up, models = await _check_ollama()
    return {
        "status": "healthy",
        "service": "module4_offline",
        "ollama_running": ollama_up,
        "ollama_models": models,
        "adapter_trained": ADAPTER_DIR.exists(),
    }


@app.get("/api/m4/status")
async def get_status(user: TokenUser = Depends(ALL_ROLES)):
    ollama_up, models = await _check_ollama()
    eval_data = json.loads(EVAL_FILE.read_text(encoding="utf-8")) if EVAL_FILE.exists() else None
    active_model = (
        OLLAMA_MODEL
        if OLLAMA_MODEL in models
        else (OLLAMA_FALLBACK_MODEL if OLLAMA_FALLBACK_MODEL in models else None)
    )
    return {
        "base_model": "qwen2.5:1.5b (Ollama Offline)",
        "active_model": active_model,
        "ollama_running": ollama_up,
        "ollama_models": models,
        "adapter_ready": bool(active_model) or ADAPTER_DIR.exists(),
        "eval_comparison": eval_data,
    }


@app.post("/api/m4/feedback")
async def offline_feedback(req: OfflineQuestionRequest, user: TokenUser = Depends(ALL_ROLES)):
    ollama_up, models = await _check_ollama()
    if not ollama_up:
        raise HTTPException(
            status_code=503,
            detail=f"Ollama is not reachable at {OLLAMA_BASE_URL}. Start Ollama and try again.",
        )

    target_model = (
        OLLAMA_MODEL
        if OLLAMA_MODEL in models
        else (OLLAMA_FALLBACK_MODEL if OLLAMA_FALLBACK_MODEL in models else None)
    )
    if not target_model:
        raise HTTPException(
            status_code=503,
            detail=f"Neither '{OLLAMA_MODEL}' nor '{OLLAMA_FALLBACK_MODEL}' is available in Ollama. Run: ollama pull qwen2.5:1.5b",
        )

    system_prompt = (
        "You are Money-Smart Banking Tutor at an Indian digital-literacy camp. "
        "Answer in 2-4 simple, accurate sentences using RBI, NPCI, and DICGC rules. "
        "Never ask for or expose UPI PINs, OTPs, CVVs, or passwords. Never give investment advice."
    )
    payload = {
        "model": target_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": req.question},
        ],
        "stream": False,
        "options": {"temperature": 0.2},
    }
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload)
        if resp.status_code != 200:
            raise HTTPException(status_code=502, detail=f"Ollama error: {resp.text}")
        answer = resp.json().get("message", {}).get("content", "").strip()

    return {
        "question": req.question,
        "answer": answer,
        "source": f"ollama:{target_model}",
    }
