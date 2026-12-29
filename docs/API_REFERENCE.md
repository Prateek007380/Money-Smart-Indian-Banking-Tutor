# API Reference

All client requests should go through the API Gateway (`http://localhost:8000`). Protected routes require a Bearer JWT token issued by `/auth/login`.

## Gateway (`:8000`)

| Method | Path | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Public | Returns gateway health and downstream status for Auth and Modules 1–4. |
| `GET` | `/api/demo/statements` | `learner`, `trainer`, `admin` | Returns synthetic sample bank statement data for demos. |

All `/auth/*` and `/api/m1/*`–`/api/m4/*` routes are proxied to their respective microservices.

## Auth Service (`:8001`)

| Method | Path | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Public | Service health and active storage backend (`mongodb` or `local_json_demo`). |
| `POST` | `/auth/signup` | Public | Register a user (`username`, `password`, `role`, `display_name`). |
| `POST` | `/auth/login` | Public | Authenticate and receive `access_token`, `refresh_token`, and user profile. |
| `POST` | `/auth/refresh` | Refresh token | Exchange a valid refresh token for a new access token. |
| `GET` | `/auth/me` | Bearer JWT | Return the authenticated user's username, role, and display name. |

Seeded synthetic demo accounts are created automatically on startup (`learner_demo`, `trainer_demo`, `admin_demo`).

## Module 1 — Multimodal Banking Tutor (`:8002`)

Requires `GEMINI_API_KEY` in `.env` and role `learner`, `trainer`, or `admin`.

| Method | Path | Body / Form | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | — | Health check and whether `GEMINI_API_KEY` is configured. |
| `POST` | `/api/m1/text` | JSON (`question`, `language_level`) | Returns structured explanation, INR example, and safety warning. |
| `POST` | `/api/m1/audio` | Multipart `file` (MP3/WAV/WEBM/OGG/M4A, max 15 MB) | Transcribes question, detects intent, answers, and scores clarity. |
| `POST` | `/api/m1/video` | Multipart `file` (MP4/WEBM/MOV, max 25 MB) | Summarizes video and generates 3 MCQs and 3–5 key terms. |
| `POST` | `/api/m1/image` | Multipart `file` (JPEG/PNG/WEBP, max 10 MB), optional `question` | Extracts masked document fields, transactions, and safety note. |

## Module 2 — Custom Transformers (`:8003`)

Requires role `learner`, `trainer`, or `admin`.

| Method | Path | Body | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | — | Health check and whether transformer checkpoints exist. |
| `GET` | `/api/m2/metrics` | — | Returns `metrics_report.json` from the checkpoints directory. |
| `POST` | `/api/m2/classify` | JSON (`query`) | Predicts banking product category and per-class scores. |
| `POST` | `/api/m2/generate-scenario` | JSON (`product`, `temperature`, `top_k`, `top_p`) | Generates a short banking scenario using the decoder LM. |
| `POST` | `/api/m2/summarize-terms` | JSON (`terms_text`) | Summarizes banking terms with the encoder-decoder model. |

## Module 3 — Grounded Banking RAG (`:8004`)

| Method | Path | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Public | Health check and count of indexed knowledge-base sources. |
| `GET` | `/api/m3/sources` | `learner`, `trainer`, `admin` | Lists indexed RBI/NPCI/DICGC sources. |
| `POST` | `/api/m3/ingest` | `trainer`, `admin` | Uploads and indexes a new document into ChromaDB. |
| `POST` | `/api/m3/search` | `learner`, `trainer`, `admin` | Retrieves top-k matching chunks (optionally filtered by `category`). |
| `POST` | `/api/m3/ask` | `learner`, `trainer`, `admin` | Answers a banking question grounded in retrieved chunks. |

## Module 4 — Offline Camp Tutor (`:8005`)

Requires a reachable local Ollama instance (`OLLAMA_BASE_URL`).

| Method | Path | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Public | Health check, Ollama availability, local models, and adapter status. |
| `GET` | `/api/m4/status` | `learner`, `trainer`, `admin` | Reports active model, Ollama models, and `eval_comparison.json` if present. |
| `POST` | `/api/m4/feedback` | `learner`, `trainer`, `admin` | Answers a banking question offline using `OLLAMA_MODEL` or fallback model. |
