from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


TEST_USERNAME = "pytest_user_2026"
TEST_PASSWORD = "TestPassword@123"


def test_register_user():
    response = client.post(
        "/users/register",
        json={
            "username": TEST_USERNAME,
            "email": "pytest_user_new@example.com",
            "password": TEST_PASSWORD
        }
    )

    # User may already exist from an earlier test run
    assert response.status_code in [200, 400]

    if response.status_code == 200:
        data = response.json()

        assert data["username"] == TEST_USERNAME
        assert data["email"] == "pytest_user_new@example.com"
        assert "password" not in data
        assert "password_hash" not in data


def test_login_user():
    response = client.post(
        "/users/login",
        data={
            "username": TEST_USERNAME,
            "password": TEST_PASSWORD
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_wrong_password():
    response = client.post(
        "/users/login",
        data={
            "username": TEST_USERNAME,
            "password": "WrongPassword@123"
        }
    )

    assert response.status_code == 401