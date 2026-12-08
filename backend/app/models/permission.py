from sqlalchemy import Column, ForeignKey, Identity, Integer, SmallInteger, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

# Many-to-many link between roles and permissions
role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", SmallInteger, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
)


class Permission(Base):
    __tablename__ = "permissions"

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    code: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)  # e.g. "emr:read"
    description: Mapped[str | None] = mapped_column(Text)
