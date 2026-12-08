from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def _need_db(db):  # skip these tests when the database isn't available
    yield


def test_list_departments():
    r = client.get("/api/v1/departments")
    assert r.status_code == 200
    assert any(d["name"] == "Cardiology" for d in r.json())


def test_list_doctors_hides_private_fields():
    r = client.get("/api/v1/doctors")
    assert r.status_code == 200
    docs = r.json()
    assert len(docs) >= 1
    assert "license_no" not in docs[0] and "user_id" not in docs[0]


def test_search_doctors_by_name():
    r = client.get("/api/v1/doctors", params={"q": "sharma"})
    assert r.status_code == 200
    assert len(r.json()) == 2  # Dr. Asha Sharma and Dr. Vikram Sharma


def test_unknown_doctor_is_404():
    assert client.get("/api/v1/doctors/999999").status_code == 404


def test_slots_endpoint_returns_free_or_booked():
    doc_id = client.get("/api/v1/doctors").json()[0]["id"]
    day = date.today() + timedelta(days=1)
    r = client.get(f"/api/v1/doctors/{doc_id}/slots", params={"date": day.isoformat()})
    assert r.status_code == 200
    assert all(s["status"] in ("free", "booked") for s in r.json())
