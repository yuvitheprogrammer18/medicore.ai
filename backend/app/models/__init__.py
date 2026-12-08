# Import every model here so Alembic's autogenerate can see it.
from app.models.appointment import Appointment, DoctorAvailability  # noqa: F401
from app.models.department import Department  # noqa: F401
from app.models.doctor import Doctor  # noqa: F401
from app.models.patient import ConsentRecord, Patient  # noqa: F401
from app.models.permission import Permission, role_permissions  # noqa: F401
from app.models.role import Role  # noqa: F401
from app.models.staff import Staff  # noqa: F401
from app.models.user import User  # noqa: F401
