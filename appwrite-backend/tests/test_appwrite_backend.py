import uuid

from fastapi.testclient import TestClient
from appwrite.services.users import Users
from appwrite.services.storage import Storage
from appwrite.services.tables_db import TablesDB

from app.main import app
from app.core.appwrite import client
from app.core.config import (
    APPWRITE_ENDPOINT,
    APPWRITE_PROJECT_ID,
    APPWRITE_API_KEY,
    APPWRITE_DATABASE_ID,
    APPWRITE_TABLE_ID,
    APPWRITE_BUCKET_ID,
)

import pytest


# ============================================================
# APPWRITE SERVICES
# ============================================================

users = Users(client)
storage = Storage(client)
tables_db = TablesDB(client)

api_client = TestClient(app)


# ============================================================
# TEST USER FIXTURE
# ============================================================

@pytest.fixture(scope="module")
def test_user():
    """
    Creates a temporary Appwrite user for API testing.
    The user is deleted after all tests finish.
    """

    email = f"pytest_{uuid.uuid4().hex[:10]}@example.com"
    password = "Test@12345"
    name = "Pytest User"

    created_user = users.create(
        user_id="unique()",
        email=email,
        password=password,
        name=name
    )

    yield {
        "id": created_user.id,
        "email": email,
        "password": password,
        "name": name,
    }

    # Cleanup test user
    try:
        users.delete(
            user_id=created_user.id
        )
    except Exception:
        pass


# ============================================================
# AUTHENTICATION FIXTURE
# ============================================================

@pytest.fixture
def auth_token(test_user):
    response = api_client.post(
        "/users/login",
        data={
            "username": test_user["email"],
            "password": test_user["password"],
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"

    return data["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    return {
        "Authorization": f"Bearer {auth_token}"
    }


# ============================================================
# APPWRITE CONNECTION TESTS
# ============================================================

def test_appwrite_connection():
    result = users.list()

    assert result is not None
    assert hasattr(result, "users")
    assert result.users is not None


def test_appwrite_users_service():
    result = users.list()

    assert result is not None
    assert hasattr(result, "users")
    assert isinstance(result.users, list)


def test_appwrite_storage_connection():
    result = storage.list_files(
        bucket_id=APPWRITE_BUCKET_ID
    )

    assert result is not None
    assert hasattr(result, "files")
    assert result.files is not None


def test_appwrite_database_connection():
    result = tables_db.list_rows(
        database_id=APPWRITE_DATABASE_ID,
        table_id=APPWRITE_TABLE_ID
    )

    assert result is not None
    assert hasattr(result, "rows")
    assert result.rows is not None


def test_storage_response_structure():
    result = storage.list_files(
        bucket_id=APPWRITE_BUCKET_ID
    )

    assert result is not None
    assert hasattr(result, "total")
    assert hasattr(result, "files")
    assert isinstance(result.files, list)


def test_database_response_structure():
    result = tables_db.list_rows(
        database_id=APPWRITE_DATABASE_ID,
        table_id=APPWRITE_TABLE_ID
    )

    assert result is not None
    assert hasattr(result, "total")
    assert hasattr(result, "rows")
    assert isinstance(result.rows, list)


def test_configuration_variables():
    assert APPWRITE_ENDPOINT
    assert APPWRITE_PROJECT_ID
    assert APPWRITE_API_KEY
    assert APPWRITE_DATABASE_ID
    assert APPWRITE_TABLE_ID
    assert APPWRITE_BUCKET_ID


def test_appwrite_client_configuration():
    assert client is not None


# ============================================================
# USER API TESTS
# ============================================================

def test_register_user():
    email = f"register_{uuid.uuid4().hex[:10]}@example.com"

    response = api_client.post(
        "/users/register",
        json={
            "email": email,
            "password": "Test@12345",
            "name": "Registration Test"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Registration successful"
    assert "user" in data
    assert data["user"]["email"] == email

    # Cleanup the newly created user
    try:
        users.delete(
            user_id=data["user"]["id"]
        )
    except Exception:
        pass


def test_login_user(test_user):
    response = api_client.post(
        "/users/login",
        data={
            "username": test_user["email"],
            "password": test_user["password"],
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(test_user):
    response = api_client.post(
        "/users/login",
        data={
            "username": test_user["email"],
            "password": "WrongPassword@999",
        }
    )

    assert response.status_code == 401

    data = response.json()

    assert data["detail"] == "Invalid email or password"


def test_get_my_profile(auth_headers, test_user):
    response = api_client.get(
        "/users/me",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Profile retrieved successfully"
    assert "user" in data
    assert data["user"]["email"] == test_user["email"]
    assert data["user"]["name"] == test_user["name"]


def test_get_my_profile_without_authentication():
    response = api_client.get(
        "/users/me"
    )

    assert response.status_code == 401


def test_get_my_profile_with_invalid_token():
    response = api_client.get(
        "/users/me",
        headers={
            "Authorization": "Bearer invalid_test_token"
        }
    )

    assert response.status_code == 401


# ============================================================
# FILE API TESTS
# ============================================================

@pytest.fixture
def uploaded_file(auth_headers):
    """
    Uploads a temporary file for a single test.
    Attempts cleanup after the test.
    """

    filename = f"pytest_{uuid.uuid4().hex[:10]}.txt"

    response = api_client.post(
        "/files/upload",
        headers=auth_headers,
        files={
            "file": (
                filename,
                b"This is an automated pytest file.",
                "text/plain"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "File uploaded successfully"
    assert data["filename"] == filename
    assert "file_id" in data
    assert "user_id" in data

    file_id = data["file_id"]

    yield data

    # Cleanup storage file
    try:
        storage.delete_file(
            bucket_id=APPWRITE_BUCKET_ID,
            file_id=file_id
        )
    except Exception:
        pass

    # Cleanup metadata row
    try:
        result = tables_db.list_rows(
            database_id=APPWRITE_DATABASE_ID,
            table_id=APPWRITE_TABLE_ID
        )

        for row in result.rows:
            if row.data.get("file_path") == file_id:
                tables_db.delete_row(
                    database_id=APPWRITE_DATABASE_ID,
                    table_id=APPWRITE_TABLE_ID,
                    row_id=row.id
                )
                break
    except Exception:
        pass


def test_file_upload(auth_headers):
    filename = f"upload_{uuid.uuid4().hex[:10]}.txt"

    response = api_client.post(
        "/files/upload",
        headers=auth_headers,
        files={
            "file": (
                filename,
                b"Testing file upload through API.",
                "text/plain"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "File uploaded successfully"
    assert data["filename"] == filename
    assert "file_id" in data
    assert "user_id" in data

    # Cleanup
    file_id = data["file_id"]

    try:
        storage.delete_file(
            bucket_id=APPWRITE_BUCKET_ID,
            file_id=file_id
        )
    except Exception:
        pass


def test_file_upload_without_authentication():
    response = api_client.post(
        "/files/upload",
        files={
            "file": (
                "unauthorized.txt",
                b"This upload should fail.",
                "text/plain"
            )
        }
    )

    assert response.status_code == 401


def test_get_files(auth_headers):
    response = api_client.get(
        "/files/",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Files retrieved successfully"
    assert "user_id" in data
    assert "files" in data
    assert isinstance(data["files"], list)


def test_get_files_without_authentication():
    response = api_client.get(
        "/files/"
    )

    assert response.status_code == 401


def test_download_file(auth_headers, uploaded_file):
    file_id = uploaded_file["file_id"]

    response = api_client.get(
        f"/files/{file_id}",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.content == b"This is an automated pytest file."
    assert "Content-Disposition" in response.headers


def test_download_nonexistent_file(auth_headers):
    fake_file_id = "nonexistent_file_id_12345"

    response = api_client.get(
        f"/files/{fake_file_id}",
        headers=auth_headers
    )

    assert response.status_code == 404


def test_delete_file(auth_headers):
    filename = f"delete_{uuid.uuid4().hex[:10]}.txt"

    upload_response = api_client.post(
        "/files/upload",
        headers=auth_headers,
        files={
            "file": (
                filename,
                b"This file will be deleted.",
                "text/plain"
            )
        }
    )

    assert upload_response.status_code == 200

    file_id = upload_response.json()["file_id"]

    delete_response = api_client.delete(
        f"/files/{file_id}",
        headers=auth_headers
    )

    assert delete_response.status_code == 200

    data = delete_response.json()

    assert data["message"] == "File deleted successfully"
    assert data["file_id"] == file_id

    # Confirm download is no longer possible
    download_response = api_client.get(
        f"/files/{file_id}",
        headers=auth_headers
    )

    assert download_response.status_code == 404


def test_delete_nonexistent_file(auth_headers):
    fake_file_id = "nonexistent_delete_id_12345"

    response = api_client.delete(
        f"/files/{fake_file_id}",
        headers=auth_headers
    )

    assert response.status_code == 404


def test_delete_file_without_authentication():
    response = api_client.delete(
        "/files/nonexistent_file_id"
    )

    assert response.status_code == 401


# ============================================================
# LOGOUT TEST
# ============================================================

def test_logout_user(test_user):
    login_response = api_client.post(
        "/users/login",
        data={
            "username": test_user["email"],
            "password": test_user["password"],
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    logout_response = api_client.post(
        "/users/logout",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert logout_response.status_code == 200

    data = logout_response.json()

    assert data["message"] == "Logout successful"