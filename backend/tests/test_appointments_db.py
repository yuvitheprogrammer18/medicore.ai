from datetime import datetime, timedelta

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.appointment import Appointment
from app.models.doctor import Doctor
from app.models.patient import Patient
from app.services.slots import IST


def _first_doctor_and_patient(db):
    doctor = db.scalars(select(Doctor)).first()
    patient = db.scalars(select(Patient)).first()
    if not doctor or not patient:
        pytest.skip("Demo data not seeded (python -m app.db.seed_demo)")
    return doctor, patient


def test_database_rejects_double_booking(db):
    doctor, patient = _first_doctor_and_patient(db)
    start = datetime(2031, 1, 6, 10, 0, tzinfo=IST)  # far-future Monday, avoids seeded rows
    end = start + timedelta(minutes=15)
    db.add(Appointment(patient_id=patient.id, doctor_id=doctor.id, slot_start=start, slot_end=end))
    db.flush()
    db.add(Appointment(patient_id=patient.id, doctor_id=doctor.id,
                       slot_start=start + timedelta(minutes=5), slot_end=end + timedelta(minutes=5)))
    with pytest.raises(IntegrityError):
        db.flush()


def test_cancelled_slot_can_be_rebooked(db):
    doctor, patient = _first_doctor_and_patient(db)
    start = datetime(2031, 1, 6, 11, 0, tzinfo=IST)
    end = start + timedelta(minutes=15)
    db.add(Appointment(patient_id=patient.id, doctor_id=doctor.id, slot_start=start, slot_end=end,
                       status="cancelled"))
    db.add(Appointment(patient_id=patient.id, doctor_id=doctor.id, slot_start=start, slot_end=end))
    db.flush()  # no error: cancelled appointments do not block the slot
