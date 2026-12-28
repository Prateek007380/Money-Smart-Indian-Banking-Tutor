"""Module 3 RAG Engine: Multi-format ingestion, ChromaDB retrieval, and grounded Gemini synthesis."""

import csv
import hashlib
import io
import json
import os
import re
from pathlib import Path
from typing import List

import chromadb
import numpy as np
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pypdf import PdfReader

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

VECTOR_DB_DIR = Path(__file__).resolve().parent / "vector_db"
KNOWLEDGE_BASE_DIR = Path(__file__).resolve().parent / "knowledge_base"
COLLECTION_NAME = "indian_banking_literacy_kb_v2"


class LocalBankingEmbeddingFunction(EmbeddingFunction[Documents]):
    """Deterministic L2-normalized word + bigram hashing embedding (works 100% offline)."""

    def __init__(self, dim: int = 384):
        self.dim = dim

    @staticmethod
    def name() -> str:
        return "local_banking_hash_v1"

    def __call__(self, input: Documents) -> Embeddings:
        vectors = []
        for text in input:
            vec = np.zeros(self.dim, dtype=np.float32)
            tokens = re.findall(r"[a-z0-9₹]+", text.lower())
            features = list(tokens) + [
                f"{tokens[i]}_{tokens[i+1]}" for i in range(len(tokens) - 1)
            ]
            for feat in features:
                digest = hashlib.md5(feat.encode("utf-8")).digest()
                idx = int.from_bytes(digest[:4], "little") % self.dim
                sign = 1.0 if (digest[4] & 1) == 0 else -1.0
                vec[idx] += sign
            norm = float(np.linalg.norm(vec))
            if norm > 0:
                vec /= norm
            vectors.append(vec.tolist())
        return vectors


_embedding_fn = LocalBankingEmbeddingFunction()
_chroma_client = chromadb.PersistentClient(path=str(VECTOR_DB_DIR))
_collection = _chroma_client.get_or_create_collection(
    name=COLLECTION_NAME,
    embedding_function=_embedding_fn,
    metadata={"hnsw:space": "cosine"},
)


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """Split text into overlapping character chunks while preserving words where possible."""
    cleaned = " ".join(text.split())
    if not cleaned:
        return []
    chunks = []
    start = 0
    while start < len(cleaned):
        end = start + chunk_size
        chunks.append(cleaned[start:end])
        if end >= len(cleaned):
            break
        start += chunk_size - overlap
    return chunks


def _upsert_chunks(
    doc_prefix: str,
    chunks: List[str],
    title: str,
    source_name: str,
    source_url: str,
    published_date: str,
    category: str,
) -> int:
    if not chunks:
        return 0
    ids = [f"{doc_prefix}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [
        {
            "title": title,
            "source_name": source_name,
            "source_url": source_url,
            "published_date": published_date,
            "category": category,
            "chunk_index": i,
        }
        for i in range(len(chunks))
    ]
    _collection.upsert(ids=ids, documents=chunks, metadatas=metadatas)
    return len(chunks)


def ingest_knowledge_base() -> dict:
    """Ingest all JSON, CSV, Markdown, and TXT files in knowledge_base/ into ChromaDB."""
    if not KNOWLEDGE_BASE_DIR.exists():
        return {"files_processed": 0, "chunks_indexed": 0}

    files_processed = 0
    total_chunks = 0

    for file_path in sorted(KNOWLEDGE_BASE_DIR.iterdir()):
        if file_path.suffix.lower() == ".json":
            records = json.loads(file_path.read_text(encoding="utf-8"))
            for rec in records:
                chunks = chunk_text(rec["content"])
                total_chunks += _upsert_chunks(
                    doc_prefix=rec["id"],
                    chunks=chunks,
                    title=rec["title"],
                    source_name=rec["source_name"],
                    source_url=rec["source_url"],
                    published_date=rec["published_date"],
                    category=rec.get("category", "general"),
                )
            files_processed += 1

        elif file_path.suffix.lower() == ".csv":
            with file_path.open("r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for idx, row in enumerate(reader):
                    text = (
                        f"Topic: {row['topic']}. Rule: {row['rule_summary']} "
                        f"Fee/Limit: {row['fee_or_limit']}."
                    )
                    chunks = chunk_text(text)
                    total_chunks += _upsert_chunks(
                        doc_prefix=f"{file_path.stem}_{idx}",
                        chunks=chunks,
                        title=row["topic"],
                        source_name=row["official_source"],
                        source_url=row["source_url"],
                        published_date=row["published_date"],
                        category="loans_and_fees",
                    )
            files_processed += 1

        elif file_path.suffix.lower() in {".md", ".txt"}:
            raw = file_path.read_text(encoding="utf-8")
            chunks = chunk_text(raw)
            total_chunks += _upsert_chunks(
                doc_prefix=file_path.stem,
                chunks=chunks,
                title="Guide to Indian Bank Statements and Cheques",
                source_name="RBI Consumer Education & NPCI CTS Guidelines",
                source_url="https://www.rbi.org.in/commonperson/English/Scripts/Home.aspx",
                published_date="2023-09-01",
                category="statements_and_cheques",
            )
            files_processed += 1

    return {
        "files_processed": files_processed,
        "chunks_indexed": total_chunks,
        "collection_count": _collection.count(),
    }


def ingest_uploaded_file(
    file_name: str,
    file_bytes: bytes,
    title: str,
    source_name: str,
    source_url: str,
    published_date: str,
    category: str,
) -> int:
    """Ingest an uploaded PDF, TXT, or MD document into ChromaDB."""
    lower = file_name.lower()
    if lower.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(file_bytes))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    elif lower.endswith((".txt", ".md")):
        text = file_bytes.decode("utf-8", errors="ignore")
    else:
        raise ValueError("Only .pdf, .txt, and .md files are supported.")

    if not text.strip():
        raise ValueError(f"No readable text extracted from {file_name}.")

    chunks = chunk_text(text)
    safe_prefix = "".join(c if c.isalnum() else "_" for c in file_name)
    return _upsert_chunks(
        doc_prefix=safe_prefix,
        chunks=chunks,
        title=title or file_name,
        source_name=source_name,
        source_url=source_url,
        published_date=published_date,
        category=category,
    )


def retrieve_chunks(question: str, top_k: int = 5, category: str | None = None) -> List[dict]:
    """Retrieve top-k relevant chunks from ChromaDB."""
    if _collection.count() == 0:
        ingest_knowledge_base()

    kwargs = {"query_texts": [question], "n_results": min(top_k, max(1, _collection.count()))}
    if category and category.strip():
        kwargs["where"] = {"category": category.strip()}

    results = _collection.query(**kwargs)
    ids = results.get("ids", [[]])[0]
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    dists = results.get("distances", [[]])[0]

    retrieved = []
    for cid, doc, meta, dist in zip(ids, docs, metas, dists):
        retrieved.append(
            {
                "chunk_id": cid,
                "title": meta.get("title", "Unknown"),
                "source_name": meta.get("source_name", "Unknown"),
                "source_url": meta.get("source_url", ""),
                "published_date": meta.get("published_date", ""),
                "category": meta.get("category", "general"),
                "text": doc,
                "distance": round(float(dist), 4) if dist is not None else None,
            }
        )
    return retrieved


def list_indexed_sources() -> List[dict]:
    """Return unique source documents currently indexed in ChromaDB."""
    if _collection.count() == 0:
        ingest_knowledge_base()
    data = _collection.get(include=["metadatas"])
    seen = {}
    for meta in data.get("metadatas", []):
        key = (meta.get("title"), meta.get("source_url"))
        if key not in seen:
            seen[key] = {
                "title": meta.get("title"),
                "source_name": meta.get("source_name"),
                "source_url": meta.get("source_url"),
                "published_date": meta.get("published_date"),
                "category": meta.get("category"),
            }
    return list(seen.values())


def ask_grounded_rag(question: str, top_k: int = 5, category: str | None = None) -> dict:
    """Retrieve top-k chunks and synthesize a grounded answer with citations."""
    chunks = retrieve_chunks(question, top_k=top_k, category=category)
    unique_sources = []
    seen_urls = set()
    for c in chunks:
        if c["title"] not in seen_urls:
            seen_urls.add(c["title"])
            unique_sources.append(
                {
                    "title": c["title"],
                    "source_name": c["source_name"],
                    "source_url": c["source_url"],
                    "published_date": c["published_date"],
                }
            )

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    chat_model = os.getenv("GEMINI_CHAT_MODEL", "gemini-2.5-flash").strip()
    if not api_key or api_key == "your-gemini-api-key-here":
        raise RuntimeError(
            "GEMINI_API_KEY is not configured in .env. Vector retrieval succeeded, "
            "but LLM synthesis requires a valid GEMINI_API_KEY."
        )

    context_blocks = "\n\n".join(
        f"[{i+1}] Title: {c['title']} ({c['source_name']}, {c['published_date']})\n"
        f"URL: {c['source_url']}\n"
        f"Content: {c['text']}"
        for i, c in enumerate(chunks)
    )

    prompt = f"""
You are Money-Smart Banking Tutor. Answer the user's question ONLY using the retrieved Indian banking sources below.
Rules:
1. Cite the source title(s) inline like [1], [2].
2. Do NOT invent banking facts, rates, or URLs not present in the context.
3. Do NOT give investment, stock, or mutual fund advice.
4. Keep the language simple, clear, and helpful for a first-time Indian bank user.
5. If the context does not contain the answer, state that clearly.

Retrieved Context:
{context_blocks}

User Question: {question}
"""
    client = genai.Client(api_key=api_key)
    resp = client.models.generate_content(
        model=chat_model,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.2),
    )

    return {
        "answer": resp.text.strip(),
        "sources": unique_sources,
        "retrieved_chunks": chunks,
        "retrieved_chunks_count": len(chunks),
    }
