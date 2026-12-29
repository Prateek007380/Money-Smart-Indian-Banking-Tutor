# Configuration & Deployment Guide

This guide documents all environment variables defined in `.env.example`, compares local Windows development against Docker Compose deployment, and lists frontend build scripts.

## Environment Variables

Copy `.env.example` to `.env` before starting the services.

| Variable | Default in `.env.example` | Used By | Purpose |
| :--- | :--- | :--- | :--- |
| `SECRET_KEY` | `change-this-to-a-long-random-secret-key` | Auth Service, `shared/auth_deps.py` | HS256 signing secret for JWT tokens (change for real deployments) |
| `ALGORITHM` | `HS256` | Auth Service, `shared/auth_deps.py` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Auth Service | Lifetime of access tokens in minutes |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Auth Service | Lifetime of refresh tokens in days |
| `MONGO_URI` | *(empty)* | Auth Service | MongoDB connection URI; leave empty for local JSON fallback (`demo_users.json`) |
| `GEMINI_API_KEY` | `your-gemini-api-key-here` | Module 1, Module 3 | Google Gemini API key required for multimodal generation and RAG answers |
| `GEMINI_CHAT_MODEL` | `gemini-2.5-flash` | Module 1, Module 3 | Gemini model used for explanations and generation |
| `GEMINI_EMBEDDING_MODEL` | `text-embedding-004` | Module 3 | Gemini embedding model |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Module 4 | Base URL of the running Ollama server |
| `OLLAMA_MODEL` | `moneysmart-tutor:1.5b` | Module 4 | Preferred fine-tuned Ollama model |
| `OLLAMA_FALLBACK_MODEL` | `qwen2.5:1.5b` | Module 4 | Fallback Ollama model when `OLLAMA_MODEL` is unavailable |
| `AUTH_SERVICE_URL` | `http://localhost:8001` | API Gateway | Auth Service target URL |
| `MODULE1_SERVICE_URL` | `http://localhost:8002` | API Gateway | Module 1 target URL |
| `MODULE2_SERVICE_URL` | `http://localhost:8003` | API Gateway | Module 2 target URL |
| `MODULE3_SERVICE_URL` | `http://localhost:8004` | API Gateway | Module 3 target URL |
| `MODULE4_SERVICE_URL` | `http://localhost:8005` | API Gateway | Module 4 target URL |

## Local Windows vs Docker Compose

| Aspect | Local Windows (`start_local.ps1`) | Docker Compose (`docker-compose.yml`) |
| :--- | :--- | :--- |
| Python environment | `.venv\Scripts\python.exe` | Per-service container images |
| User storage | `services/auth_service/demo_users.json` (when `MONGO_URI` is empty) | `mongo:7` container with `mongo_data` volume |
| Vector storage | Local `services/module3_rag/vector_db` | Persistent `chroma_data` Docker volume |
| Service URLs | `http://localhost:8001`–`8005` | Docker bridge DNS (`http://auth_service:8001`, etc.) |
| Frontend access | Vite dev server at `http://localhost:5173` | Nginx container at `http://localhost:80` |
| Gateway access | `http://127.0.0.1:8000` | `http://localhost:8000` |

## Frontend Build Scripts

Defined in `frontend/package.json`:

- `npm run dev` — Start the Vite development server
- `npm run build` — Run TypeScript type-checking (`tsc`) and build production assets (`vite build`)
- `npm run preview` — Preview the production build locally
