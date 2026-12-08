import os

os.environ.setdefault("DATABASE_URL", "postgresql+psycopg2://postgres:devpass@localhost:5432/medicore")

import pytest  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.db.session import SessionLocal  # noqa: E402


@pytest.fixture()
def db():
    """A DB session that is always rolled back, so tests never change your data.
    Skips (instead of failing) when Postgres is not running or not migrated."""
    session = SessionLocal()
    try:
        session.execute(text("SELECT 1 FROM appointments LIMIT 1"))
    except Exception:
        session.close()
        pytest.skip("Postgres not running or migrations not applied (alembic upgrade head)")
    try:
        yield session
    finally:
        session.rollback()
        session.close()
