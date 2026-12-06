# Setup and Git workflow

## First time on a new laptop
1. Install Python 3.13 (or 3.12), Node.js LTS, Git, Docker Desktop, VS Code.
2. `git clone` the repo, then `Copy-Item .env.example .env` and set `JWT_SECRET`.
3. Follow the Quick start in the root `README.md`.

## Git workflow (2 people)
```powershell
git checkout main; git pull
git checkout -b feat/<area>-<name>
# ...work...
git add .; git commit -m "feat: short description"
git push -u origin feat/<area>-<name>
```
Open a Pull Request on GitHub, ask your teammate to review, then merge.

## Common errors
| Problem | Fix |
|---|---|
| `Activate.ps1 cannot be loaded` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `connection refused` on 5432 | `docker compose up -d db`, then `docker ps` |
| `password authentication failed` | Password in `.env` must match `DB_PASSWORD` (default `devpass`) |
| `ModuleNotFoundError: app` | Run `uvicorn` / `alembic` from inside `backend/` |
| Port 5432 already used | Stop the local Postgres service, or map `5433:5432` and update `DATABASE_URL` |
| CORS error in browser | Add the frontend URL to `CORS_ORIGINS` in `.env`, restart uvicorn |
| `alembic upgrade head` says relation exists | Table was created manually; run `alembic stamp head` |

## Day 2 plan
- Person A: models + migrations for users, patients, doctors, departments, appointments; seed data.
- Person B: doctor cards and patient registration screens; EDA notebooks for Pima and Wisconsin datasets.
