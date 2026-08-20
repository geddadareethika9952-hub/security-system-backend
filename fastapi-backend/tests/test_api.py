from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Security System Backend Running"


def test_database_connection():
    response = client.get("/database-test")

    assert response.status_code == 200
    assert response.json()["database"] == "Connected Successfully"


def test_me_without_token():
    response = client.get("/users/me")

    assert response.status_code == 401


def test_file_list_without_token():
    response = client.get("/files/")

    assert response.status_code == 401


def test_file_download_without_token():
    response = client.get("/files/1/download")

    assert response.status_code == 401


def test_file_delete_without_token():
    response = client.delete("/files/1")

    assert response.status_code == 401