"""Module 1: Multimodal Indian Banking Tutor FastAPI Service."""

import json
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from google import genai
from google.genai import types

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.auth_deps import TokenUser, require_roles  # noqa: E402
from schemas import (  # noqa: E402
    AudioTutorResponse,
    ImageDocumentResponse,
    TextQuestionRequest,
    TextTutorResponse,
    VideoTutorResponse,
)

load_dotenv(ROOT_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
CHAT_MODEL = os.getenv("GEMINI_CHAT_MODEL", "gemini-2.5-flash").strip()

app = FastAPI(
    title="Money-Smart Module 1: Multimodal Banking Tutor",
    description="Text, Audio, Video, and Document Image analysis with strict Pydantic JSON schemas.",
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

SENSITIVE_PATTERN = re.compile(
    r"\b(upi\s*pin|atm\s*pin|otp|cvv|password)\b", re.IGNORECASE
)


def _get_gemini_client() -> genai.Client:
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your-gemini-api-key-here":
        raise HTTPException(
            status_code=503,
            detail="GEMINI_API_KEY is not configured in .env. Please add a valid key.",
        )
    return genai.Client(api_key=GEMINI_API_KEY)


@app.exception_handler(HTTPException)
async def http_exception_json_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "status_code": exc.status_code},
    )


@app.exception_handler(Exception)
async def unhandled_exception_json_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": f"Internal error: {str(exc)}", "status_code": 500},
    )


@app.get("/health")
async def health():
    configured = bool(GEMINI_API_KEY and GEMINI_API_KEY != "your-gemini-api-key-here")
    return {
        "status": "healthy",
        "service": "module1_multimodal",
        "model": CHAT_MODEL,
        "gemini_configured": configured,
    }


@app.post("/api/m1/text", response_model=TextTutorResponse)
async def explain_text_question(
    req: TextQuestionRequest, user: TokenUser = Depends(ALL_ROLES)
):
    """Answer an Indian banking question with explanation, example, and safety warning."""
    if SENSITIVE_PATTERN.search(req.question):
        # Safety guardrail: remind user never to share credentials
        safety_prefix = (
            "Safety reminder: Never share your UPI PIN, OTP, ATM PIN, CVV, or passwords with anyone. "
        )
    else:
        safety_prefix = ""

    client = _get_gemini_client()
    prompt = f"""
You are Money-Smart Banking Tutor for first-time Indian bank users.
Explain Indian banking concepts (savings accounts, cheques, bank statements, loans/EMI, UPI safety, RBI/NPCI/DICGC rules) in simple English.
Never give investment or stock-picking advice. Never ask for or expose UPI PINs, OTPs, passwords, or full card numbers.

User question: "{req.question}"
Detail level: "{req.language_level}"

Return strictly valid JSON matching:
{{
  "explanation": "Clear, simple explanation grounded in Indian banking practices",
  "example": "A concrete everyday Indian example (using INR / ₹)",
  "warning": "A practical safety warning or common mistake to avoid"
}}
"""
    resp = client.models.generate_content(
        model=CHAT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.3,
            response_mime_type="application/json",
            response_schema=TextTutorResponse,
        ),
    )
    parsed = TextTutorResponse.model_validate_json(resp.text)
    if safety_prefix:
        parsed.warning = safety_prefix + parsed.warning
    return parsed


@app.post("/api/m1/audio", response_model=AudioTutorResponse)
async def analyze_audio_question(
    file: UploadFile = File(...),
    user: TokenUser = Depends(ALL_ROLES),
):
    """Transcribe a spoken money question, detect intent, answer simply, and score clarity."""
    allowed_types = {
        "audio/mpeg",
        "audio/mp3",
        "audio/wav",
        "audio/webm",
        "audio/ogg",
        "audio/mp4",
    }
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported audio type '{file.content_type}'. Allowed: MP3, WAV, WEBM, OGG, M4A.",
        )

    audio_bytes = await file.read()
    if len(audio_bytes) > 15 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Audio file exceeds 15 MB limit.")

    client = _get_gemini_client()
    audio_part = types.Part.from_bytes(data=audio_bytes, mime_type=file.content_type)
    prompt = """
You are Money-Smart Banking Tutor for Indian bank users.
Listen to the user's spoken banking question and return strictly valid JSON:
{
  "transcript": "Exact transcript of what the user said",
  "intent": "Short category such as upi_safety, bank_statement, loan_emi, cheque_usage, or account_basics",
  "answer": "Simple, accurate Indian banking answer in plain English (no investment advice)",
  "understanding_score": 85
}
understanding_score must be an integer 0-100 reflecting how clearly the speaker's question/concept was expressed.
"""
    resp = client.models.generate_content(
        model=CHAT_MODEL,
        contents=[audio_part, prompt],
        config=types.GenerateContentConfig(
            temperature=0.3,
            response_mime_type="application/json",
            response_schema=AudioTutorResponse,
        ),
    )
    return AudioTutorResponse.model_validate_json(resp.text)


@app.post("/api/m1/video", response_model=VideoTutorResponse)
async def analyze_banking_video(
    file: UploadFile = File(...),
    user: TokenUser = Depends(ALL_ROLES),
):
    """Summarize a banking-basics video and generate MCQs and key terms."""
    allowed_types = {"video/mp4", "video/webm", "video/quicktime"}
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported video type '{file.content_type}'. Allowed: MP4, WEBM, MOV.",
        )

    video_bytes = await file.read()
    if len(video_bytes) > 25 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Video file exceeds 25 MB limit.")

    client = _get_gemini_client()
    video_part = types.Part.from_bytes(data=video_bytes, mime_type=file.content_type)
    prompt = """
You are Money-Smart Banking Tutor. Analyze this banking-basics educational video.
Return strictly valid JSON:
{
  "summary": "Clear 3-5 sentence summary of the video",
  "mcqs": [
    {
      "question": "Multiple choice question based on the video",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_answer": "Option A"
    }
  ],
  "key_terms": [
    { "term": "Term name", "definition": "Simple definition" }
  ]
}
Provide 3 MCQs and 3-5 key terms.
"""
    resp = client.models.generate_content(
        model=CHAT_MODEL,
        contents=[video_part, prompt],
        config=types.GenerateContentConfig(
            temperature=0.3,
            response_mime_type="application/json",
            response_schema=VideoTutorResponse,
        ),
    )
    return VideoTutorResponse.model_validate_json(resp.text)


@app.post("/api/m1/image", response_model=ImageDocumentResponse)
async def analyze_document_image(
    file: UploadFile = File(...),
    question: str = Form(default="Explain the fields and transactions in this banking document."),
    user: TokenUser = Depends(ALL_ROLES),
):
    """Analyze a synthetic bank statement or cheque image and return structured fields & transactions."""
    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported image type '{file.content_type}'. Allowed: JPEG, PNG, WEBP.",
        )

    image_bytes = await file.read()
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image file exceeds 10 MB limit.")

    client = _get_gemini_client()
    image_part = types.Part.from_bytes(data=image_bytes, mime_type=file.content_type)
    prompt = f"""
You are Money-Smart Banking Tutor analyzing a sample/synthetic Indian bank statement or cheque image.
User request: "{question}"

Extract the visible fields and any transaction rows. Mask any sensitive full account/card numbers if present.
Return strictly valid JSON:
{{
  "document_type": "bank_statement or cheque or passbook",
  "fields": [
    {{ "name": "Field label (e.g. IFSC Code, MICR, Opening Balance, Debit, Credit)", "value": "Observed value", "meaning": "Simple explanation of what this field means for a bank user" }}
  ],
  "transactions": [
    {{ "date": "DD-MM-YYYY", "description": "Narration", "type": "DEBIT or CREDIT", "amount": "₹0.00", "balance": "₹0.00" }}
  ],
  "safety_note": "Reminder about document safety and verifying synthetic/demo data"
}}
If the image is a cheque with no transaction table, return an empty list [] for transactions.
"""
    resp = client.models.generate_content(
        model=CHAT_MODEL,
        contents=[image_part, prompt],
        config=types.GenerateContentConfig(
            temperature=0.2,
            response_mime_type="application/json",
            response_schema=ImageDocumentResponse,
        ),
    )
    return ImageDocumentResponse.model_validate_json(resp.text)
