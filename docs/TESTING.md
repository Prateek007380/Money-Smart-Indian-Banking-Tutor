# Testing & Verification Guide

This guide covers how to verify the backend microservices, integration tests, and frontend build without modifying application data.

## 1. Backend Integration Tests

The repository includes `tests/test_backend.py`, which exercises:
- Auth Service health check, seeded demo login (`learner_demo`, `trainer_demo`), and protected `/auth/me` access
- Module 3 RAG RBAC (learners can search/list sources, only trainers/admins can ingest)
- Module 2 custom transformer endpoints (`/api/m2/classify`, `/api/m2/generate-scenario`, `/api/m2/summarize-terms`)
- API Gateway `/api/demo/statements` authentication and response payload

Run from the repository root with `.venv` activated:

```powershell
.venv\Scripts\activate
pytest tests/test_backend.py -v
```

> Note: Running `test_module3_rag_rbac_and_search` ingests a small sample note (`sample_note.txt`) into the local ChromaDB vector store.

## 2. Live Service Health Checks

After starting services with `start_local.ps1` or `docker compose up -d --build`, check the Gateway aggregate health endpoint:

```powershell
curl http://localhost:8000/health
```

Expected response includes `"status": "healthy"` for `api_gateway` and individual status objects for `auth`, `m1`, `m2`, `m3`, and `m4`.

## 3. Frontend Type-Check & Build

From the `frontend/` directory:

```powershell
cd frontend
npm run build
```

This runs TypeScript type checking (`tsc`) followed by the Vite production bundle (`vite build`).
