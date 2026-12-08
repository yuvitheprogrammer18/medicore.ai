"""Seed reference data (roles + permissions). Safe to run many times.
Run from the backend folder:  python -m app.db.seed
Demo people and appointments are seeded separately:  python -m app.db.seed_demo
"""
from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.permission import Permission, role_permissions
from app.models.role import Role

ROLES = ["admin", "doctor", "nurse", "receptionist", "lab_tech", "pharmacist", "patient"]

# permission code -> roles that hold it (Day 3 turns this into route protection)
PERMISSIONS: dict[str, list[str]] = {
    "patient:read": ["admin", "doctor", "nurse", "receptionist"],
    "patient:write": ["admin", "receptionist"],
    "doctor:read": ROLES,
    "doctor:write": ["admin"],
    "appointment:read": ["admin", "doctor", "nurse", "receptionist", "patient"],
    "appointment:write": ["admin", "receptionist", "patient"],
    "emr:read": ["admin", "doctor", "nurse", "patient"],
    "emr:write": ["doctor"],
    "lab:read": ["admin", "doctor", "nurse", "lab_tech", "patient"],
    "lab:write": ["lab_tech"],
    "pharmacy:read": ["admin", "doctor", "pharmacist"],
    "pharmacy:write": ["pharmacist"],
    "bed:read": ["admin", "doctor", "nurse", "receptionist"],
    "bed:write": ["admin", "nurse", "receptionist"],
    "billing:read": ["admin", "receptionist", "patient"],
    "billing:write": ["admin", "receptionist"],
    "prediction:run": ["doctor"],
    "prediction:read": ["admin", "doctor", "patient"],
    "audit:read": ["admin"],
    "user:manage": ["admin"],
}


def run() -> None:
    with SessionLocal() as db:
        for i, name in enumerate(ROLES, start=1):
            if not db.get(Role, i):
                db.add(Role(id=i, name=name, description=f"{name} role"))
        db.flush()

        role_ids = {r.name: r.id for r in db.scalars(select(Role))}
        existing = {p.code: p for p in db.scalars(select(Permission))}
        for code in PERMISSIONS:
            if code not in existing:
                perm = Permission(code=code, description=code.replace(":", " "))
                db.add(perm)
                existing[code] = perm
        db.flush()

        linked = {(r, p) for r, p in db.execute(select(role_permissions.c.role_id, role_permissions.c.permission_id))}
        for code, roles in PERMISSIONS.items():
            for role in roles:
                key = (role_ids[role], existing[code].id)
                if key not in linked:
                    db.execute(role_permissions.insert().values(role_id=key[0], permission_id=key[1]))
        db.commit()
    print(f"Seeded {len(ROLES)} roles and {len(PERMISSIONS)} permissions")


if __name__ == "__main__":
    run()
