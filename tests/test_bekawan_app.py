import json

import pytest
from werkzeug.security import generate_password_hash

import app as app_module


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Use isolated JSON files so tests never modify the repository's demo data."""
    files = {
        "mahasiswa": tmp_path / "mahasiswa.json",
        "kendaraan": tmp_path / "kendaraan.json",
        "area_parkir": tmp_path / "area_parkir.json",
        "data_parkir": tmp_path / "data_parkir.json",
        "users": tmp_path / "users.json",
    }
    monkeypatch.setattr(app_module, "FILES", files)

    initial_data = {
        "mahasiswa": [{"id_mahasiswa": 1, "nim": "103012430035", "nama": "Test Mahasiswa"}],
        "kendaraan": [{"id_kendaraan": 1, "id_mahasiswa": 1, "nomor_polisi": "D 1234 ABC"}],
        "area_parkir": [{"id_area": 1, "nama_area": "Area A", "kapasitas": 10}],
        "data_parkir": [],
        "users": [{
            "id": 1,
            "nama": "Penguji",
            "email": "tester@example.com",
            "password": generate_password_hash("password123"),
        }],
    }
    for entity, path in files.items():
        path.write_text(json.dumps(initial_data[entity]), encoding="utf-8")

    app_module.app.config.update(TESTING=True, SECRET_KEY="test-secret")
    with app_module.app.test_client() as test_client:
        yield test_client


def login(client):
    with client.session_transaction() as session:
        session["user"] = {
            "id": 1,
            "nama": "Penguji",
            "email": "tester@example.com",
        }


def test_health_endpoint_is_public(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_dashboard_api_requires_login(client):
    response = client.get("/api/dashboard")
    assert response.status_code == 401
    assert response.get_json()["success"] is False


def test_dashboard_returns_capacity_and_counts(client):
    login(client)
    response = client.get("/api/dashboard")
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["success"] is True
    assert payload["data"]["total_kapasitas"] == 10
    assert payload["data"]["mahasiswa"] == 1
    assert payload["data"]["tersedia"] == 10


def test_create_student_and_reject_duplicate_nim(client):
    login(client)

    created = client.post(
        "/api/mahasiswa",
        json={"nim": "103012430036", "nama": "Mahasiswa Baru"},
    )
    assert created.status_code == 201
    assert created.get_json()["data"]["id_mahasiswa"] == 2

    duplicate = client.post(
        "/api/mahasiswa",
        json={"nim": "103012430035", "nama": "Nama Duplikat"},
    )
    assert duplicate.status_code == 400
    assert "NIM sudah terdaftar" in duplicate.get_json()["message"]


def test_profile_page_is_available(client):
    response = client.get("/profil")
    assert response.status_code == 200
    assert b"Profil" in response.data or b"Kelompok" in response.data
