
from fastapi.testclient import TestClient

from app.main import app
from app.routes.users import login_attempts
from app.core.security import (
    create_access_token,
    blacklist_token,
    is_token_blacklisted
)


client = TestClient(app)


TEST_USERNAME = "rate_limit_user_2026"
TEST_PASSWORD = "CorrectPassword@123"


def test_login_rate_limit():

    login_attempts.pop(TEST_USERNAME, None)

    register_response = client.post(
        "/users/register",
        json={
            "username": TEST_USERNAME,
            "email": "rate_limit_user_new@example.com",
            "password": TEST_PASSWORD
        }
    )

    assert register_response.status_code in [200, 400]

    # First failed login
    response = client.post(
        "/users/login",
        data={
            "username": TEST_USERNAME,
            "password": "WrongPassword@123"
        }
    )
    assert response.status_code == 401

    # Second failed login
    response = client.post(
        "/users/login",
        data={
            "username": TEST_USERNAME,
            "password": "WrongPassword@123"
        }
    )
    assert response.status_code == 401

    # Third failed login
    response = client.post(
        "/users/login",
        data={
            "username": TEST_USERNAME,
            "password": "WrongPassword@123"
        }
    )
    assert response.status_code == 401

    # Fourth attempt must be blocked
    response = client.post(
        "/users/login",
        data={
            "username": TEST_USERNAME,
            "password": "WrongPassword@123"
        }
    )
    assert response.status_code == 429

    login_attempts.pop(TEST_USERNAME, None)


def test_invalid_token_rejected():

    response = client.get(
        "/users/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401


def test_logout_blacklists_token():

    # Make sure the test user exists
    register_response = client.post(
        "/users/register",
        json={
            "username": "logout_test_user_2026",
            "email": "logout_test_user_2026@example.com",
            "password": "LogoutPassword@123"
        }
    )

    assert register_response.status_code in [200, 400]

    # Login
    login_response = client.post(
        "/users/login",
        data={
            "username": "logout_test_user_2026",
            "password": "LogoutPassword@123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    # Token should work before logout
    response = client.get(
        "/users/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

    # Logout
    logout_response = client.post(
        "/users/logout",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert logout_response.status_code == 200

    # Token should now be blacklisted
    assert is_token_blacklisted(token) is True

    # Same token must no longer work
    response = client.get(
        "/users/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401


def test_token_without_subject_rejected():

    token = create_access_token(
        data={
            "user": "test"
        }
    )

    response = client.get(
        "/users/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401


def test_blacklisted_token_is_rejected():

    token = create_access_token(
        data={
            "sub": "test_blacklist_user"
        }
    )

    blacklist_token(token)

    response = client.get(
        "/users/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401