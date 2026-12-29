# Architecture Overview

Money-Smart Indian Banking Tutor is structured as a microservices platform behind a single FastAPI API Gateway, paired with a React + TypeScript + Vite frontend.

## Service Map

| Component | Directory | Default Port | Responsibility |
| :--- | :--- | :--- | :--- |
| Frontend | `frontend/` | `5173` (dev) / `80` (Docker) | React + Vite UI served via Nginx in Docker. |
| API Gateway | `gateway/` | `8000` | Single public entry point, proxies `/auth/*` and `/api/m1/*`–`/api/m4/*`, serves synthetic demo statements. |
| Auth Service | `services/auth_service/` | `8001` | bcrypt password hashing, JWT issuance/refresh, role claims (`learner`, `trainer`, `admin`). |
| Module 1 | `services/module1_multimodal/` | `8002` | Gemini-powered text, audio, video, and document image tutoring with Pydantic JSON schemas. |
| Module 2 | `services/module2_transformers/` | `8003` | Local PyTorch encoder classifier, decoder scenario generator, and encoder-decoder term summarizer. |
| Module 3 | `services/module3_rag/` | `8004` | ChromaDB vector search and grounded Q&A over RBI, NPCI, and DICGC documents. |
| Module 4 | `services/module4_offline/` | `8005` | Offline banking Q&A using local Ollama (`qwen2.5:1.5b` / `moneysmart-tutor:1.5b`). |
| Shared Auth | `shared/auth_deps.py` | — | Shared JWT verification and `require_roles` FastAPI dependency. |

## Authentication & Authorization Flow

1. A client authenticates against `POST /auth/login` via the Gateway.
2. Auth Service verifies the password hash with `bcrypt` and returns a short-lived access token and a refresh token containing `sub` (username), `role`, and `type`.
3. Subsequent requests include `Authorization: Bearer <access_token>`.
4. Each downstream service validates the token locally using `shared/auth_deps.py` and the shared `SECRET_KEY` and `ALGORITHM` from `.env`.
5. Role-based access control restricts document ingestion (`POST /api/m3/ingest`) to `trainer` and `admin` roles while allowing all three roles to query learning endpoints.

## Storage & Deployment

- **Auth storage:** Uses MongoDB (`MONGO_URI`) when configured (such as inside `docker-compose.yml`), and automatically falls back to `services/auth_service/demo_users.json` for local development when `MONGO_URI` is empty.
- **Vector storage:** Module 3 persists ChromaDB data under `services/module3_rag/vector_db` (mounted as the `chroma_data` volume in Docker).
- **Docker networking:** All containers run on the private `banking_net` bridge network. Only the Gateway (`8000`) and Frontend (`80`) publish host ports.
- **Local Windows development:** `start_local.ps1` launches all six FastAPI services from `.venv` on `127.0.0.1` ports `8000`–`8005`.
