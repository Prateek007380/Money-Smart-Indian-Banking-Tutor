# Frontend Workspace & Component Guide

The web client lives in `frontend/` and is built with React 18, TypeScript, Vite 6, and `lucide-react`.

## Navigation Tabs (`frontend/src/App.tsx`)

After signing in via `AuthView`, learners, trainers, and admins access six workspace views from the sidebar:

| Tab ID | Sidebar Label | Component File | Primary Purpose |
| :--- | :--- | :--- | :--- |
| `chat` | Banking Tutor | `ChatTutorView.tsx` | Text-based banking education chat (with `New chat` reset support) |
| `statements` | Statements & Cheques | `StatementAnalyzerView.tsx` | Synthetic bank statement and cheque exploration/analysis |
| `voice` | Voice Tutor | `VoiceTutorView.tsx` | Audio question upload and transcription tutor |
| `language` | Language Tools | `SmartLanguageToolsView.tsx` | Classification, scenario generation, and term summarization tools |
| `knowledge` | Knowledge Library | `KnowledgeBaseView.tsx` | Grounded RAG search, Q&A, and role-gated ingestion (`userRole` prop) |
| `offline` | Offline Tutor | `OfflineTutorView.tsx` | Local Ollama-backed offline Q&A interface |

## Supporting Files

- `frontend/src/components/AuthView.tsx` — Sign-in and registration screen shown when no stored JWT token is active.
- `frontend/src/components/WelcomeVisual.tsx` — Welcome illustration component.
- `frontend/src/components/MlLabView.tsx` — Additional ML lab view component.
- `frontend/src/services/api.ts` — API Gateway client and stored auth helpers (`getStoredAuth`, `clearAuth`).
- `frontend/src/types/banking.ts` — TypeScript definitions including `AuthUser`.
- `frontend/src/styles.css` — Application layout, responsive sidebar, and theme styling.

## UI Safety Features

- Displays a persistent **Safety guidelines** popover in the top bar reminding users never to share UPI PINs, OTPs, CVVs, or passwords and to use synthetic demo data only.
- Displays the active user's display name and role badge (`learner`, `trainer`, or `admin`) in the sidebar footer alongside **Sign Out**.
- Supports responsive mobile navigation with an accessible Escape-key close handler.
