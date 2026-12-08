from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class DepartmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str | None = None
    floor: str | None = None


class DoctorOut(BaseModel):
    """Public doctor profile. Never exposes the licence number or user account."""
    id: int
    full_name: str
    specialization: str
    department_id: int
    department: str
    experience_years: int | None = None
    consultation_fee: Decimal
    languages: list[str] = []
    bio: str | None = None


class SlotOut(BaseModel):
    start: datetime
    end: datetime
    status: str  # "free" | "booked"
