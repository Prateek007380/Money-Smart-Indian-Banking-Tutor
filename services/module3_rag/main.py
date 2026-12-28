"""Module 3 FastAPI Service: Grounded Indian Banking RAG."""

import sys
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from shared.auth_deps import TokenUser, require_roles  # noqa: E402
from rag_service import (  # noqa: E402
    ask_grounded_rag,
    ingest_knowledge_base,
    ingest_uploaded_file,
    list_indexed_sources,
    retrieve_chunks,
)
from schemas import RagQueryRequest, RagQueryResponse  # noqa: E402

app = FastAPI(
    title="Money-Smart Module 3: Grounded Banking RAG",
    description="ChromaDB RAG over official RBI, NPCI, and DICGC sources.",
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
TRAINER_OR_ADMIN = require_roles(["trainer", "admin"])


@app.on_event("startup")
async def startup_ingest():
    ingest_knowledge_base()


@app.get("/health")
async def health():
    sources = list_indexed_sources()
    return {
        "status": "healthy",
        "service": "module3_rag",
        "indexed_sources_count": len(sources),
    }


@app.get("/api/m3/sources")
async def get_sources(user: TokenUser = Depends(ALL_ROLES)):
    return {"sources": list_indexed_sources()}


@app.post("/api/m3/ingest")
async def upload_and_ingest(
    file: UploadFile = File(...),
    title: str = Form(default=""),
    source_name: str = Form(default="Uploaded Banking Document"),
    source_url: str = Form(default="https://www.rbi.org.in"),
    published_date: str = Form(default="2024-01-01"),
    category: str = Form(default="general"),
    user: TokenUser = Depends(TRAINER_OR_ADMIN),
):
    raw_bytes = await file.read()
    try:
        count = ingest_uploaded_file(
            file_name=file.filename,
            file_bytes=raw_bytes,
            title=title,
            source_name=source_name,
            source_url=source_url,
            published_date=published_date,
            category=category,
        )
        return {
            "status": "success",
            "file_name": file.filename,
            "chunks_indexed": count,
        }
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))


@app.post("/api/m3/search")
async def vector_search(req: RagQueryRequest, user: TokenUser = Depends(ALL_ROLES)):
    chunks = retrieve_chunks(req.question, top_k=req.top_k, category=req.category)
    return {"retrieved_chunks": chunks, "count": len(chunks)}


@app.post("/api/m3/ask", response_model=RagQueryResponse)
async def ask_rag(req: RagQueryRequest, user: TokenUser = Depends(ALL_ROLES)):
    try:
        result = ask_grounded_rag(
            question=req.question, top_k=req.top_k, category=req.category
        )
        return RagQueryResponse(**result)
    except RuntimeError as re_err:
        raise HTTPException(status_code=503, detail=str(re_err))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
