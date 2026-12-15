import json

import app as app_module


def setup_client(tmp_path, monkeypatch):
    paths = {
        "mahasiswa": tmp_path / "mahasiswa.json",
        "kendaraan": tmp_path / "kendaraan.json",
        "area_parkir": tmp_path / "area_parkir.json",
        "data_parkir": tmp_path / "data_parkir.json",
        "users": tmp_path / "users.json",
    }
    initial = {
        "mahasiswa": [{"id_mahasiswa": 1, "nim": "10300001", "nama": "Mahasiswa Uji"}],
        "kendaraan": [{"id_kendaraan": 1, "id_mahasiswa": 1, "nomor_polisi": "D 1234 ABC"}],
        "area_parkir": [{"id_area": 1, "nama_area": "Area Uji", "kapasitas": 1}],
        "data_parkir": [],
        "users": [],
    }
    for key, path in paths.items():
        path.write_text(json.dumps(initial[key]), encoding="utf-8")
    monkeypatch.setattr(app_module, "FILES", paths)
    app_module.app.config.update(TESTING=True, SECRET_KEY="test-secret-key")
    return app_module.app.test_client()


def login(client):
    with client.session_transaction() as session:
        session["user"] = {"id": 1, "nama": "Tester", "email": "test@example.com"}


def test_health_endpoint(tmp_path, monkeypatch):
    client = setup_client(tmp_path, monkeypatch)
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_protected_api_requires_login(tmp_path, monkeypatch):
    client = setup_client(tmp_path, monkeypatch)
    response = client.get("/api/dashboard")
    assert response.status_code == 401


def test_register_and_login(tmp_path, monkeypatch):
    client = setup_client(tmp_path, monkeypatch)
    response = client.post("/register", data={
        "nama": "Tester", "email": "TEST@example.com", "password": "password123"
    })
    assert response.status_code == 302
    users = json.loads(app_module.FILES["users"].read_text(encoding="utf-8"))
    assert users[0]["email"] == "test@example.com"
    assert users[0]["password"] != "password123"

    response = client.post("/login", data={
        "email": "test@example.com", "password": "password123"
    })
    assert response.status_code == 302
    with client.session_transaction() as session:
        assert session["user"]["email"] == "test@example.com"


def test_duplicate_student_is_rejected(tmp_path, monkeypatch):
    client = setup_client(tmp_path, monkeypatch)
    login(client)
    response = client.post("/api/mahasiswa", json={
        "nim": "10300001", "nama": "Nama Duplikat"
    })
    assert response.status_code == 400
    assert "NIM sudah terdaftar" in response.get_json()["message"]


def test_parking_entry_exit_and_capacity(tmp_path, monkeypatch):
    client = setup_client(tmp_path, monkeypatch)
    login(client)

    entry = client.post("/api/parkir/masuk", json={
        "nim": "10300001", "id_kendaraan": 1, "id_area": 1
    })
    assert entry.status_code == 201
    assert entry.get_json()["data"]["status"] == "masuk"

    duplicate = client.post("/api/parkir/masuk", json={
        "nim": "10300001", "id_kendaraan": 1, "id_area": 1
    })
    assert duplicate.status_code == 400

    exit_response = client.post("/api/parkir/keluar", json={"nim": "10300001"})
    assert exit_response.status_code == 200
    assert exit_response.get_json()["data"]["status"] == "keluar"

    dashboard = client.get("/api/dashboard").get_json()["data"]
    assert dashboard["terisi"] == 0
    assert dashboard["tersedia"] == 1

    students = json.loads(app_module.FILES["mahasiswa"].read_text(encoding="utf-8"))
    students.append({"id_mahasiswa": 2, "nim": "10300002", "nama": "Mahasiswa Kedua"})
    app_module.FILES["mahasiswa"].write_text(json.dumps(students), encoding="utf-8")
    vehicles = json.loads(app_module.FILES["kendaraan"].read_text(encoding="utf-8"))
    vehicles.append({"id_kendaraan": 2, "id_mahasiswa": 2, "nomor_polisi": "D 5678 DEF"})
    app_module.FILES["kendaraan"].write_text(json.dumps(vehicles), encoding="utf-8")

    first = client.post("/api/parkir/masuk", json={
        "nim": "10300001", "id_kendaraan": 1, "id_area": 1
    })
    assert first.status_code == 201
    second = client.post("/api/parkir/masuk", json={
        "nim": "10300002", "id_kendaraan": 2, "id_area": 1
    })
    assert second.status_code == 400
    assert "penuh" in second.get_json()["message"].lower()
