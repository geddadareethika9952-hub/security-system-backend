from io import BytesIO

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


USER_A = {
    "username": "file_user_a_2026",
    "email": "file_user_a_2026@example.com",
    "password": "FilePasswordA@123"
}

USER_B = {
    "username": "file_user_b_2026",
    "email": "file_user_b_2026@example.com",
    "password": "FilePasswordB@123"
}


def login(username, password):
    response = client.post(
        "/users/login",
        data={
            "username": username,
            "password": password
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


def test_user_b_cannot_access_user_a_file():

    # Register User A
    response = client.post(
        "/users/register",
        json=USER_A
    )

    # User may already exist if test was run before
    assert response.status_code in [200, 400]

    # Register User B
    response = client.post(
        "/users/register",
        json=USER_B
    )

    assert response.status_code in [200, 400]

    # Login User A
    token_a = login(
        USER_A["username"],
        USER_A["password"]
    )

    # User A uploads a file
    response = client.post(
        "/files/upload",
        headers={
            "Authorization": f"Bearer {token_a}"
        },
        files={
            "uploaded_file": (
                "user_a_secret.txt",
                BytesIO(b"User A private file"),
                "text/plain"
            )
        }
    )

    assert response.status_code == 200

    file_id = response.json()["id"]

    # Login User B
    token_b = login(
        USER_B["username"],
        USER_B["password"]
    )

    # User B tries to access User A's file
    response = client.get(
        f"/files/{file_id}",
        headers={
            "Authorization": f"Bearer {token_b}"
        }
    )

    assert response.status_code == 403

    # User B tries to download User A's file
    response = client.get(
        f"/files/{file_id}/download",
        headers={
            "Authorization": f"Bearer {token_b}"
        }
    )

    assert response.status_code == 403

    # User B tries to delete User A's file
    response = client.delete(
        f"/files/{file_id}",
        headers={
            "Authorization": f"Bearer {token_b}"
        }
    )

    assert response.status_code == 403