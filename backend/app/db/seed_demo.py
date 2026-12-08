"""Seed SYNTHETIC demo data: departments, doctors, staff, patients, availability, appointments.

Run from the backend folder:
    python -m app.db.seed          # roles + permissions (once)
    python -m app.db.seed_demo     # demo people and appointments
    python -m app.db.seed_demo --reset   # wipe demo tables first (dev only)

Everything here is fake. Names, phones and ABHA numbers are random; no real person is represented.
"""
import os
import random
import sys
from datetime import date, datetime, time, timedelta

from faker import Faker
from sqlalchemy import select, text

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.appointment import Appointment, DoctorAvailability
from app.models.department import Department
from app.models.doctor import Doctor
from app.models.patient import ConsentRecord, Patient
from app.models.role import Role
from app.models.staff import Staff
from app.models.user import User
from app.services.slots import IST, generate_slots

DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "Demo@12345")  # synthetic accounts only
random.seed(42)
fake = Faker("en_IN")
Faker.seed(42)

DEPARTMENTS = [
    ("General Medicine", "Primary care and internal medicine", "Ground"),
    ("Cardiology", "Heart and blood-vessel care", "1"),
    ("Endocrinology", "Diabetes, thyroid and hormone care", "1"),
    ("Orthopaedics", "Bones, joints and sports injuries", "2"),
    ("Paediatrics", "Child health", "2"),
    ("Gynaecology", "Women's health", "3"),
    ("Oncology", "Cancer screening and care", "3"),
    ("Emergency", "24x7 emergency care", "Ground"),
]

# (name, department, years, fee, languages)
DOCTORS = [
    ("Dr. Asha Sharma", "Cardiology", 14, 800, ["English", "Hindi"]),
    ("Dr. Vikram Sharma", "Orthopaedics", 11, 700, ["English", "Hindi", "Punjabi"]),
    ("Dr. Meera Iyer", "Endocrinology", 9, 750, ["English", "Hindi", "Tamil"]),
    ("Dr. Rohan Mehta", "General Medicine", 7, 500, ["English", "Hindi", "Gujarati"]),
    ("Dr. Priya Nair", "Paediatrics", 12, 600, ["English", "Hindi", "Malayalam"]),
    ("Dr. Farhan Qureshi", "Oncology", 16, 1000, ["English", "Hindi", "Urdu"]),
    ("Dr. Sunita Reddy", "Gynaecology", 13, 700, ["English", "Hindi", "Telugu"]),
    ("Dr. Arjun Das", "Emergency", 8, 400, ["English", "Hindi", "Bengali"]),
]

STAFF = [
    ("admin@medicore.demo", "Anita Verma", "admin", "Hospital Administrator", None),
    ("reception@medicore.demo", "Kiran Joshi", "receptionist", "Front Desk Executive", "General Medicine"),
    ("nurse@medicore.demo", "Sneha Pillai", "nurse", "Staff Nurse", "Emergency"),
    ("lab@medicore.demo", "Imran Sheikh", "lab_tech", "Lab Technician", "General Medicine"),
    ("pharmacy@medicore.demo", "Deepak Rao", "pharmacist", "Pharmacist", "General Medicine"),
]

ALLERGIES = ["Penicillin", "Sulfa drugs", "Peanuts", "Dust", "Latex", "Aspirin"]
CONDITIONS = ["Hypertension", "Type 2 diabetes", "Asthma", "Hypothyroidism", "Anaemia"]
REASONS = ["Routine check-up", "Follow-up visit", "Fever and cold", "Chest discomfort", "Back pain",
           "Blood sugar review", "Skin rash", "Headache", "Report review"]


def _email(name: str) -> str:
    slug = name.lower().replace("dr. ", "").replace(" ", ".")
    return f"{slug}@medicore.demo"


def reset(db) -> None:
    if settings.env != "dev":
        sys.exit("Refusing to reset: ENV is not 'dev'.")
    db.execute(text(
        "TRUNCATE appointments, consent_records, doctor_availability, patients, staff, doctors, "
        "departments, users RESTART IDENTITY CASCADE"
    ))
    db.commit()
    print("Demo tables cleared.")


def run(do_reset: bool = False) -> None:
    with SessionLocal() as db:
        if do_reset:
            reset(db)
        if db.scalars(select(User).where(User.email == "admin@medicore.demo")).first():
            print("Demo data already present. Use --reset to rebuild it.")
            return
        roles = {r.name: r.id for r in db.scalars(select(Role))}
        if "admin" not in roles:
            sys.exit("Roles missing. Run:  python -m app.db.seed   first.")
        pwd = hash_password(DEMO_PASSWORD)  # one hash reused: fine for synthetic demo accounts

        # Departments
        depts = {}
        for name, desc, floor in DEPARTMENTS:
            d = Department(name=name, description=desc, floor=floor)
            db.add(d)
            depts[name] = d
        db.flush()

        # Non-doctor staff
        for i, (email, name, role, title, dept) in enumerate(STAFF, start=1):
            u = User(email=email, password_hash=pwd, role_id=roles[role], full_name=name,
                     phone=f"9000000{i:03d}")
            db.add(u)
            db.flush()
            db.add(Staff(user_id=u.id, department_id=depts[dept].id if dept else None,
                         employee_code=f"EMP-{i:04d}", designation=title,
                         shift=random.choice(["morning", "evening"]), joined_on=date(2024, 1, 1)))

        # Doctors, with weekly availability
        doctors: list[Doctor] = []
        for i, (name, dept, years, fee, langs) in enumerate(DOCTORS, start=1):
            u = User(email=_email(name), password_hash=pwd, role_id=roles["doctor"], full_name=name,
                     phone=f"9100000{i:03d}")
            db.add(u)
            db.flush()
            doc = Doctor(user_id=u.id, department_id=depts[dept].id, specialization=dept,
                         license_no=f"SYN-DOC-{i:04d}", experience_years=years,
                         consultation_fee=fee, languages=langs,
                         bio=f"{name} has {years} years of experience in {dept}. (Synthetic profile)")
            db.add(doc)
            db.flush()
            doctors.append(doc)
            for dow in range(0, 6):  # Mon-Sat mornings
                db.add(DoctorAvailability(doctor_id=doc.id, day_of_week=dow, start_time=time(9, 0),
                                          end_time=time(13, 0), slot_minutes=15 if i % 2 else 20))
            if i % 3 == 0:  # some doctors also work Mon/Wed/Fri afternoons
                for dow in (0, 2, 4):
                    db.add(DoctorAvailability(doctor_id=doc.id, day_of_week=dow, start_time=time(15, 0),
                                              end_time=time(18, 0), slot_minutes=15))
        db.flush()

        # Patients (first one gets a portal login: patient@medicore.demo)
        patients: list[Patient] = []
        for n in range(1, 51):
            gender = random.choice(["male", "female"])
            name = fake.name_male() if gender == "male" else fake.name_female()
            user_id = None
            email = f"patient{n:02d}@medicore.demo"
            if n == 1:
                u = User(email="patient@medicore.demo", password_hash=pwd, role_id=roles["patient"],
                         full_name=name, phone="9000000101")
                db.add(u)
                db.flush()
                user_id, email = u.id, u.email
            p = Patient(
                uhid=f"MC-2026-{n:06d}", user_id=user_id, full_name=name,
                dob=date.today() - timedelta(days=random.randint(18 * 365, 85 * 365)),
                gender=gender, phone=f"{random.choice('6789')}{random.randint(100000000, 999999999)}",
                email=email, address=f"{fake.street_address()}, {fake.city()} (synthetic)",
                blood_group=random.choice(["A+", "A-", "B+", "B-", "AB+", "O+", "O-"]),
                allergies=random.sample(ALLERGIES, k=random.choice([0, 0, 1, 2])),
                chronic_conditions=random.sample(CONDITIONS, k=random.choice([0, 0, 1, 2])),
                emergency_contact_name=fake.name(),
                emergency_contact_phone=f"{random.choice('6789')}{random.randint(100000000, 999999999)}",
                abha_id_masked=f"XX-XXXX-XXXX-{random.randint(1000, 9999)}",
                primary_doctor_id=random.choice(doctors).id, is_synthetic=True,
            )
            db.add(p)
            patients.append(p)
        db.flush()

        # Consent: everyone consents to treatment; ~80% to the AI assistant; ~60% to AI screening
        for p in patients:
            for purpose, chance in (("treatment", 1.0), ("ai_assistant", 0.8), ("ai_screening", 0.6),
                                    ("notifications", 0.9)):
                if random.random() <= chance:
                    db.add(ConsentRecord(patient_id=p.id, purpose=purpose, granted=True, policy_version="v1.0"))

        # Appointments: a week back to a week ahead; distinct slots, so no overlaps
        today = date.today()
        count = 0
        for doc in doctors:
            windows = db.scalars(select(DoctorAvailability).where(DoctorAvailability.doctor_id == doc.id)).all()
            for offset in range(-7, 8):
                day = today + timedelta(days=offset)
                slots = []
                for w in windows:
                    if w.day_of_week == day.weekday():
                        slots += generate_slots(day, w.start_time, w.end_time, w.slot_minutes)
                for s, e in random.sample(slots, k=min(len(slots), random.randint(2, 6))):
                    if offset < 0:
                        status = random.choices(["completed", "no_show", "cancelled"], [0.8, 0.1, 0.1])[0]
                    else:
                        status = "booked" if random.random() > 0.1 else "cancelled"
                    db.add(Appointment(patient_id=random.choice(patients).id, doctor_id=doc.id,
                                       slot_start=s, slot_end=e, status=status,
                                       reason=random.choice(REASONS),
                                       source=random.choice(["reception", "portal"])))
                    count += 1
        db.commit()
        print(f"Seeded {len(DEPARTMENTS)} departments, {len(DOCTORS)} doctors, {len(STAFF)} staff, "
              f"{len(patients)} patients, {count} appointments.")
        print(f"Demo logins (password: {DEMO_PASSWORD}): admin@, reception@, nurse@, lab@, pharmacy@, "
              f"patient@, asha.sharma@ ... medicore.demo")


if __name__ == "__main__":
    run(do_reset="--reset" in sys.argv)
