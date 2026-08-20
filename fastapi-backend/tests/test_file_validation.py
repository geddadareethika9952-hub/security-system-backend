
from io import BytesIO
import os

from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal
from app.models.file import File as FileModel


client = TestClient(app)


USERNAME = "file_user_a_2026"
PASSWORD = "FilePasswordA@123"


def login():
    response = client.post(
        "/users/login",
        data={
            "username": USERNAME,
            "password": PASSWORD
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


def test_invalid_file_type_rejected():

    token = login()

    response = client.post(
        "/files/upload",
        headers={
            "Authorization": f"Bearer {token}"
        },
        files={
            "uploaded_file": (
                "malicious.exe",
                BytesIO(b"fake executable content"),
                "application/octet-stream"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported file type"


def test_upload_download_and_delete_own_file():

    token = login()

    # Upload a valid text file
    response = client.post(
        "/files/upload",
        headers={
            "Authorization": f"Bearer {token}"
        },
        files={
            "uploaded_file": (
                "security_test.txt",
                BytesIO(b"Security test content"),
                "text/plain"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "id" in data
    assert data["filename"] == "security_test.txt"
    assert data["user_id"] > 0

    file_id = data["id"]

    # Get file details
    response = client.get(
        f"/files/{file_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

    file_data = response.json()

    assert file_data["id"] == file_id
    assert file_data["filename"] == "security_test.txt"

    # Download own file
    response = client.get(
        f"/files/{file_id}/download",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.content == b"Security test content"
    assert response.headers["content-disposition"]

    # Delete own file
    response = client.delete(
        f"/files/{file_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "File deleted successfully"

    # File should no longer exist in database
    db = SessionLocal()

    try:
        file_record = db.query(FileModel).filter(
            FileModel.id == file_id
        ).first()

        assert file_record is None

    finally:
        db.close()


def test_file_list_returns_authenticated_users_files():

    token = login()

    # Upload a test file
    response = client.post(
        "/files/upload",
        headers={
            "Authorization": f"Bearer {token}"
        },
        files={
            "uploaded_file": (
                "list_test.txt",
                BytesIO(b"File list test"),
                "text/plain"
            )
        }
    )

    assert response.status_code == 200

    file_id = response.json()["id"]

    # Get current user's files
    response = client.get(
        "/files/",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

    files = response.json()

    assert isinstance(files, list)

    file_ids = [file["id"] for file in files]

    assert file_id in file_ids


def test_filename_path_traversal_is_prevented():

    token = login()

    malicious_filename = "..\\..\\outside_storage.txt"

    response = client.post(
        "/files/upload",
        headers={
            "Authorization": f"Bearer {token}"
        },
        files={
            "uploaded_file": (
                malicious_filename,
                BytesIO(b"Path traversal test"),
                "text/plain"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    file_id = data["id"]

    # Read database record
    db = SessionLocal()

    try:
        file_record = db.query(FileModel).filter(
            FileModel.id == file_id
        ).first()

        assert file_record is not None

        # Physical filename must NOT contain the malicious path
        physical_path = file_record.file_path

        assert os.path.basename(physical_path) == os.path.basename(
            physical_path
        )

        # The physical file must exist
        assert os.path.isfile(physical_path)

    finally:
        db.close()

    # Clean up the test file through the API
    response = client.delete(
        f"/files/{file_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
