from datetime import datetime, time

from sqlalchemy import (
    BigInteger, Boolean, CheckConstraint, DateTime, ForeignKey, Identity, Index, Integer, SmallInteger, String, Text, Time,
    func, text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

ACTIVE_STATUSES = ("booked", "checked_in", "in_consultation")


class DoctorAvailability(Base):
    """Weekly working hours. day_of_week: 0 = Monday ... 6 = Sunday (Python's date.weekday())."""

    __tablename__ = "doctor_availability"
    __table_args__ = (
        CheckConstraint("day_of_week BETWEEN 0 AND 6", name="ck_avail_day"),
        CheckConstraint("end_time > start_time", name="ck_avail_times"),
        CheckConstraint("slot_minutes BETWEEN 5 AND 120", name="ck_avail_slot"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    doctor_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False)
    day_of_week: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    slot_minutes: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text("15"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))


class Appointment(Base):
    """The database itself prevents double booking: see the exclusion constraint
    `ex_appointments_no_overlap` created in migration 0002 (PostgreSQL btree_gist)."""

    __tablename__ = "appointments"
    __table_args__ = (
        CheckConstraint("slot_end > slot_start", name="ck_appt_times"),
        CheckConstraint(
            "status IN ('booked','checked_in','in_consultation','completed','cancelled','no_show')",
            name="ck_appt_status",
        ),
        CheckConstraint("source IN ('reception','portal','assistant')", name="ck_appt_source"),
        Index("ix_appt_doctor_time", "doctor_id", "slot_start"),
        Index("ix_appt_patient", "patient_id", "slot_start"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    patient_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("patients.id"), nullable=False)
    doctor_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("doctors.id"), nullable=False)
    slot_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    slot_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default=text("'booked'"))
    token_no: Mapped[int | None] = mapped_column(Integer)
    reason: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(15), nullable=False, server_default=text("'reception'"))
    created_by: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
