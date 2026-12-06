import os

os.environ.setdefault("DATABASE_URL", "postgresql+psycopg2://postgres:devpass@localhost:5432/medicore")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)


def test_openapi_available():
    r = client.get("/openapi.json")
    assert r.status_code == 200
    assert "/health" in r.json()["paths"]
