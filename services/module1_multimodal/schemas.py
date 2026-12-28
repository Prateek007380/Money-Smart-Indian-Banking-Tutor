"""Pydantic schemas enforcing consistent JSON responses for Module 1."""

from typing import List, Optional
from pydantic import BaseModel, Field


class TextQuestionRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=1000)
    language_level: str = Field(default="simple", description="simple or detailed")


class TextTutorResponse(BaseModel):
    explanation: str
    example: str
    warning: str


class AudioTutorResponse(BaseModel):
    transcript: str
    intent: str
    answer: str
    understanding_score: int = Field(..., ge=0, le=100)


class VideoMCQ(BaseModel):
    question: str
    options: List[str]
    correct_answer: str


class VideoKeyTerm(BaseModel):
    term: str
    definition: str


class VideoTutorResponse(BaseModel):
    summary: str
    mcqs: List[VideoMCQ]
    key_terms: List[VideoKeyTerm]


class DocumentField(BaseModel):
    name: str
    value: str
    meaning: str


class ExtractedTransaction(BaseModel):
    date: str
    description: str
    type: str = Field(description="DEBIT or CREDIT")
    amount: str
    balance: Optional[str] = None


class ImageDocumentResponse(BaseModel):
    document_type: str = Field(default="bank_document")
    fields: List[DocumentField]
    transactions: List[ExtractedTransaction] = Field(default_factory=list)
    safety_note: str = Field(
        default="Synthetic/demo document analysis. Never share UPI PIN, OTP, CVV, or passwords."
    )
