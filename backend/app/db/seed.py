"""Seed reference data. Run from the backend folder:  python -m app.db.seed"""
from app.db.session import SessionLocal
from app.models.role import Role

ROLES = ["admin", "doctor", "nurse", "receptionist", "lab_tech", "pharmacist", "patient"]


def run() -> None:
    with SessionLocal() as db:
        for i, name in enumerate(ROLES, start=1):
            if not db.get(Role, i):
                db.add(Role(id=i, name=name, description=f"{name} role"))
        db.commit()
    print("Seeded roles:", ", ".join(ROLES))


if __name__ == "__main__":
    run()
