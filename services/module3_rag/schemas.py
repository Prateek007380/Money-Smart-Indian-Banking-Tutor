"""Pydantic schemas for Module 3 Grounded Indian Banking RAG Service."""

from typing import List, Optional
from pydantic import BaseModel, Field


class RagQueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=10)
    category: Optional[str] = Field(default=None)


class RetrievedChunk(BaseModel):
    chunk_id: str
    title: str
    source_name: str
    source_url: str
    published_date: str
    category: str
    text: str
    distance: Optional[float] = None


class RagQueryResponse(BaseModel):
    answer: str
    sources: List[dict]
    retrieved_chunks: List[RetrievedChunk]
    retrieved_chunks_count: int
    disclaimer: str = (
        "Educational information grounded in official RBI, NPCI, and DICGC sources. "
        "This is not investment or legal advice."
    )
