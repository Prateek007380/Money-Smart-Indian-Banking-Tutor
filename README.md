# Money-Smart Banking Tutor – Indian Banking Education Using Generative AI

**Problem Statement #9 (Financial Literacy):** An end-to-end microservices platform that helps first-time Indian bank users understand bank statements, cheques, loans/EMIs, DICGC deposit insurance, and UPI safety through text, voice, video, and document images.

## Architecture

```mermaid
flowchart LR
  User["React + Vite Frontend (Port 5173 / 80)"] --> GW["API Gateway (Port 8000)"]
  GW --> AUTH["Auth Service (Port 8001) - JWT + bcrypt"]
  GW --> M1["Module 1: Multimodal Tutor (Port 8002)"]
  GW --> M2["Module 2: Custom Transformers (Port 8003)"]
  GW --> M3["Module 3: Grounded RAG + ChromaDB (Port 8004)"]
  GW --> M4["Module 4: Offline QLoRA Qwen2.5-1.5B (Port 8005)"]
  AUTH --> DB["MongoDB / Local JSON Demo Store"]
```

## Demo Credentials (Synthetic Accounts Only)

| Role | Username | Password |
| :--- | :--- | :--- |
| Learner | `learner_demo` | `Learner@123` |
| Camp Trainer | `trainer_demo` | `Trainer@123` |
| Admin | `admin_demo` | `Admin@123` |

## Windows Local Setup (`.venv` + Vite)

1. **Create `.env` from template** and add your `GEMINI_API_KEY`:
   ```cmd
   copy .env.example .env
   ```
2. **Create and activate Python `.venv`**, then install dependencies:
   ```cmd
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Train Module 2 custom transformers & evaluate Module 3 RAG**:
   ```cmd
   python services\module2_transformers\train_and_eval.py
   python services\module3_rag\evaluate_rag.py
   ```
4. **Start all backend microservices & API Gateway**:
   ```powershell
   powershell -ExecutionPolicy Bypass -File start_local.ps1
   ```
5. **Start the React + Vite frontend**:
   ```cmd
   cd frontend
   npm install
   npm run dev
   ```
   Open `http://localhost:5173` in your browser.

## Docker Microservice Deployment

```cmd
docker compose up -d --build
```
The React + Vite frontend is exposed on port `80` and routes `/auth/*` and `/api/*` through the API Gateway (`8000`) on the private `banking_net` Docker network.

## Safety & Banking Data Rules
- Grounded in official RBI, NPCI, and DICGC publications with document titles, source URLs, and publication dates.
- Never requests or exposes UPI PINs, OTPs, CVVs, or passwords.
- Uses synthetic demo accounts and synthetic bank statements only.
- Produces no investment or stock-picking advice.

## Documentation
- [API Reference](docs/API_REFERENCE.md) — Endpoints, roles, and request summaries for the Gateway and Modules 1–4.
- [Architecture Overview](docs/ARCHITECTURE.md) — Service map, JWT flow, storage backends, and deployment layout.
- [Testing & Verification](docs/TESTING.md) — Running `pytest`, health checks, and frontend builds.
- [Local Setup & Troubleshooting](docs/TROUBLESHOOTING.md) — Fixes for common Windows, `.venv`, Gemini, and Ollama issues.
- [Configuration & Deployment](docs/CONFIGURATION.md) — Environment variables, Docker vs local comparison, and frontend scripts.
- [Knowledge Base Catalog](docs/KNOWLEDGE_BASE.md) — Bundled RBI, NPCI, and DICGC reference sources for Module 3 RAG.
- [Frontend Guide](docs/FRONTEND_GUIDE.md) — Workspace navigation tabs, components, and UI safety features.
- [Evaluation Metrics](docs/EVALUATION_METRICS.md) — Recorded evaluation metrics for Modules 2, 3, and 4.
- [Changelog](CHANGELOG.md) — Version notes.
