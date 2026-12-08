from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.db.session import get_db
from app.models.appointment import ACTIVE_STATUSES, Appointment, DoctorAvailability
from app.models.department import Department
from app.models.doctor import Doctor
from app.schemas.directory import DepartmentOut, DoctorOut, SlotOut
from app.services.slots import IST, generate_slots

# NOTE: these read-only directory endpoints are public for now. Day 3 adds login + RBAC.
router = APIRouter(prefix="/api/v1", tags=["directory"])


def _doctor_out(d: Doctor) -> DoctorOut:
    return DoctorOut(
        id=d.id,
        full_name=d.user.full_name,
        specialization=d.specialization,
        department_id=d.department_id,
        department=d.department.name,
        experience_years=d.experience_years,
        consultation_fee=d.consultation_fee,
        languages=d.languages or [],
        bio=d.bio,
    )


@router.get("/departments", response_model=list[DepartmentOut])
def list_departments(db: Session = Depends(get_db)):
    return db.scalars(select(Department).where(Department.is_active).order_by(Department.name)).all()


@router.get("/doctors", response_model=list[DoctorOut])
def list_doctors(
    department_id: int | None = None,
    q: str | None = Query(None, max_length=60, description="Search by doctor name or specialization"),
    db: Session = Depends(get_db),
):
    stmt = select(Doctor).options(joinedload(Doctor.user), joinedload(Doctor.department))
    if department_id:
        stmt = stmt.where(Doctor.department_id == department_id)
    doctors = db.scalars(stmt).unique().all()
    if q:
        needle = q.strip().lower()
        doctors = [d for d in doctors if needle in d.user.full_name.lower() or needle in d.specialization.lower()]
    return [_doctor_out(d) for d in sorted(doctors, key=lambda d: d.user.full_name)]


@router.get("/doctors/{doctor_id}", response_model=DoctorOut)
def get_doctor(doctor_id: int, db: Session = Depends(get_db)):
    d = db.scalars(
        select(Doctor).options(joinedload(Doctor.user), joinedload(Doctor.department)).where(Doctor.id == doctor_id)
    ).first()
    if not d:
        raise HTTPException(404, "Doctor not found")
    return _doctor_out(d)


@router.get("/doctors/{doctor_id}/slots", response_model=list[SlotOut])
def doctor_slots(doctor_id: int, date_: date = Query(..., alias="date"), db: Session = Depends(get_db)):
    if not db.get(Doctor, doctor_id):
        raise HTTPException(404, "Doctor not found")
    windows = db.scalars(
        select(DoctorAvailability).where(
            DoctorAvailability.doctor_id == doctor_id,
            DoctorAvailability.day_of_week == date_.weekday(),
            DoctorAvailability.is_active,
        )
    ).all()
    day_start = datetime.combine(date_, datetime.min.time(), tzinfo=IST)
    day_end = datetime.combine(date_, datetime.max.time(), tzinfo=IST)
    taken = db.scalars(
        select(Appointment.slot_start).where(
            Appointment.doctor_id == doctor_id,
            Appointment.status.in_(ACTIVE_STATUSES),
            Appointment.slot_start >= day_start,
            Appointment.slot_start <= day_end,
        )
    ).all()
    taken_set = {t.astimezone(IST) for t in taken}
    now = datetime.now(IST)
    out: list[SlotOut] = []
    for w in sorted(windows, key=lambda w: w.start_time):
        for s, e in generate_slots(date_, w.start_time, w.end_time, w.slot_minutes):
            if e <= now:
                continue  # don't offer slots that already passed
            out.append(SlotOut(start=s, end=e, status="booked" if s in taken_set else "free"))
    return out
