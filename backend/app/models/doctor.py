from decimal import Decimal

from sqlalchemy import ARRAY, BigInteger, CheckConstraint, ForeignKey, Identity, Integer, Numeric, SmallInteger, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Doctor(Base):
    __tablename__ = "doctors"
    __table_args__ = (
        CheckConstraint("experience_years BETWEEN 0 AND 60", name="ck_doctor_experience"),
        CheckConstraint("consultation_fee >= 0", name="ck_doctor_fee"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), unique=True, nullable=False)
    department_id: Mapped[int] = mapped_column(Integer, ForeignKey("departments.id"), nullable=False)
    specialization: Mapped[str] = mapped_column(String(80), nullable=False)
    license_no: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)  # synthetic
    experience_years: Mapped[int | None] = mapped_column(SmallInteger)
    consultation_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    languages: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False, server_default=text("'{}'"))
    bio: Mapped[str | None] = mapped_column(Text)

    user = relationship("User")
    department = relationship("Department")
