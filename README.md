# MediCore AI — Intelligent Hospital Management System

> An AI-powered hospital platform for smarter patient care, resource management, and clinical decision support.

**Academic demo project. Synthetic data only. Never use real patient data.**
All AI output is *clinical decision support / screening assistance only* and is not a diagnosis.

## Repo layout

| Folder | Purpose |
|---|---|
| `backend/` | FastAPI + SQLAlchemy + Alembic API |
| `frontend/` | React + Vite + TypeScript + Tailwind UI |
| `ml/` | Diabetes and breast-cancer screening models (training, evaluation, inference) |
| `ai-assistant/` | RAG + tool-calling multimodal assistant |
| `docs/` | Architecture, API docs, model cards, test report |
| `data/` | `raw/` public datasets, `synthetic/` generated demo data (gitignored) |
| `tests/` | End-to-end and security tests |
| `deployment/` | Dockerfiles, scripts, hosting config |

## Quick start (Windows PowerShell)

Prerequisites: Python 3.13 (3.12 also fine), Node.js LTS, Git, Docker Desktop.

```powershell
# 1. Settings
Copy-Item .env.example .env        # then edit JWT_SECRET

# 2. Database (Docker)
docker compose up -d db

# 3. Backend
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head               # creates all tables
python -m app.db.seed              # roles + permissions
python -m app.db.seed_demo         # synthetic doctors, patients, appointments
uvicorn app.main:app --reload --port 8000
# open http://localhost:8000/health and http://localhost:8000/docs

# 4. Frontend (new terminal)
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
# open http://localhost:5173  -> "API status: connected"
```

See `docs/SETUP.md` for troubleshooting and the Git workflow, and `docs/DAY2.md` for the Day 2 guide.

## Team workflow

- `main` is protected. Work on branches named `feat/<area>-<name>`, open a Pull Request, and have the other person review it.
- Never commit `.env`.
