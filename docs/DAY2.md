# Day 2: core tables, demo data, doctor screens

## What Day 2 adds
**Backend (Person A)**
- Migration `0002_core_tables`: permissions, role_permissions, users, departments, staff, doctors, doctor_availability, patients, consent_records, appointments.
- Database-level double-booking protection (`ex_appointments_no_overlap`, PostgreSQL `btree_gist`).
- Seed scripts: `app.db.seed` (roles + 20 permissions) and `app.db.seed_demo` (8 departments, 8 doctors, 5 staff, 50 synthetic patients, about 400 appointments).
- Read-only API: `GET /api/v1/departments`, `/api/v1/doctors`, `/api/v1/doctors/{id}`, `/api/v1/doctors/{id}/slots?date=YYYY-MM-DD`. These are public until login arrives on Day 3.
- Tests: slot generator, double-booking rejection, directory API.

**Frontend (Person B)**
- Router with sidebar layout (mobile friendly), Doctors page (search, department filter, availability slots), Register-patient form with validation and consent (validates only; saving arrives Day 3).
- Loading, empty and error states.

**ML (Person B)**
- `ml/notebooks/01_eda_cancer.py` and `02_eda_diabetes.py`: percent-format notebooks (open in VS Code and click "Run Cell", or run with `python`).

## How to apply
1. Unzip `medicore-day2.zip` **on top of your repo folder** and choose "Replace" for files that already exist.
2. In the repo folder: `git checkout -b feat/day2-core-tables`

## Run it (backend)
```powershell
docker compose up -d db
cd backend
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt          # adds bcrypt and faker
alembic upgrade head                     # runs 0002
python -m app.db.seed                    # roles + permissions
python -m app.db.seed_demo               # demo people and appointments
pytest -q                                # expect 11 passed
uvicorn app.main:app --reload --port 8000
```
Check in the browser:
- http://localhost:8000/docs shows the new `directory` endpoints.
- http://localhost:8000/api/v1/doctors lists 8 doctors.
- http://localhost:8000/api/v1/doctors?q=sharma returns Dr. Asha Sharma and Dr. Vikram Sharma.

To rebuild the demo data: `python -m app.db.seed_demo --reset` (works only when `ENV=dev`).
Demo logins (used from Day 3): `admin@`, `reception@`, `nurse@`, `lab@`, `pharmacy@`, `patient@`, `asha.sharma@` + `medicore.demo`, password `Demo@12345`. These are synthetic accounts.

## Run it (frontend)
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173, then click **Doctors** (cards + "View availability") and **Patients** (registration form).

## Inspect the database (optional)
```powershell
docker exec -it medicore-db psql -U postgres -d medicore -c "\dt"
docker exec -it medicore-db psql -U postgres -d medicore -c "select uhid, full_name from patients limit 5;"
```

## ML notebooks
```powershell
cd ml
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python notebooks\01_eda_cancer.py
```
For diabetes, first save the Pima CSV as `data/raw/pima_diabetes.csv`, then run `python notebooks\02_eda_diabetes.py`.

## Commit and push
```powershell
git add .
git status        # .env must NOT be listed
git commit -m "feat: core tables, demo seed data, doctor directory API and screens"
git push -u origin feat/day2-core-tables
```
Open a Pull Request on GitHub, ask your teammate to review it, then merge.

## Day 2 checklist
- [ ] `alembic upgrade head` ran 0002 without errors
- [ ] `pytest -q` passes (11 tests)
- [ ] `/api/v1/doctors` returns 8 doctors
- [ ] Doctors page shows cards, search works, "View availability" shows time chips
- [ ] Register-patient form shows errors for bad input and a success card for valid input
- [ ] EDA script for cancer runs and prints the class balance

## Common errors
| Problem | Fix |
|---|---|
| `Can't locate revision 0002` or migration errors | Make sure `alembic/versions/0002_core_tables.py` exists, then `alembic upgrade head` |
| `could not open extension control file ... btree_gist` | Use the `postgres:16` Docker image from `docker-compose.yml` (it includes the extension) |
| `Roles missing. Run: python -m app.db.seed` | Run `python -m app.db.seed` before `seed_demo` |
| `relation "users" already exists` | A table was created by hand. Reset: `docker compose down -v`, `docker compose up -d db`, then redo migration and seeds |
| Doctors page shows red error | Backend not running, or `VITE_API_URL` wrong in `frontend/.env` |
| Tests say `skipped` | Postgres is off or not migrated/seeded (tests skip instead of failing) |

## Tomorrow (Day 3)
Login and permissions: `POST /api/v1/auth/login` with JWT, a `require_permission` dependency, route protection, audit-log table and middleware, and patient create/search endpoints. The registration form will start saving.
