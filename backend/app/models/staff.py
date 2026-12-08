from datetime import date

from sqlalchemy import BigInteger, CheckConstraint, Date, ForeignKey, Identity, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Staff(Base):
    __tablename__ = "staff"
    __table_args__ = (CheckConstraint("shift IN ('morning','evening','night')", name="ck_staff_shift"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), unique=True, nullable=False)
    department_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("departments.id"))
    employee_code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    designation: Mapped[str | None] = mapped_column(String(80))
    shift: Mapped[str | None] = mapped_column(String(10))
    joined_on: Mapped[date | None] = mapped_column(Date)

    user = relationship("User")
    department = relationship("Department")
