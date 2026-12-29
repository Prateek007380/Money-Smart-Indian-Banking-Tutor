# Local Setup & Troubleshooting

Common issues encountered when running Money-Smart Indian Banking Tutor locally on Windows or with Docker.

## `.venv` not found when running `start_local.ps1`

`start_local.ps1` expects a virtual environment at `.venv\Scripts\python.exe` in the repository root. Create it and install dependencies first:

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Module 1 returns `503: GEMINI_API_KEY is not configured`

1. Copy `.env.example` to `.env` if you have not already done so.
2. Replace `GEMINI_API_KEY=your-gemini-api-key-here` with a valid Gemini API key.
3. Restart Module 1 (or all services) so the updated `.env` is loaded.

## Module 4 returns `503: Ollama is not reachable` or model missing

Module 4 connects to `OLLAMA_BASE_URL` (default `http://127.0.0.1:11434`).
- Make sure Ollama is running locally before calling `/api/m4/feedback`.
- Pull the fallback model if `moneysmart-tutor:1.5b` is not built locally:
  ```cmd
  ollama pull qwen2.5:1.5b
  ```

## Gateway reports a downstream service as `unreachable`

- Verify all six services started cleanly on ports `8000`–`8005`.
- Check for port conflicts in PowerShell:
  ```powershell
  Get-NetTCPConnection -LocalPort 8000,8001,8002,8003,8004,8005 -ErrorAction SilentlyContinue
  ```
- In Docker Compose, make sure `docker compose ps` shows every service running and healthy.

## Auth Service uses local JSON instead of MongoDB

When `MONGO_URI` in `.env` is blank (the default for local Windows dev), `services/auth_service/main.py` automatically falls back to `services/auth_service/demo_users.json`. Set `MONGO_URI` in `.env` if you want to connect to a running MongoDB instance.

## Frontend cannot connect to the backend

Ensure the API Gateway is listening on `http://localhost:8000` and that you started the frontend from `frontend/` using `npm run dev` (default port `5173`).
