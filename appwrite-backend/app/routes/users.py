from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr

from appwrite.services.account import Account
from appwrite.client import Client

from app.core.appwrite import client
from app.core.config import (
    APPWRITE_ENDPOINT,
    APPWRITE_PROJECT_ID
)
from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="users/login"
)


# =========================
# REGISTRATION SCHEMA
# =========================

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str = ""


# =========================
# SIMPLE LOGIN RATE LIMIT
# =========================

login_attempts = {}

MAX_LOGIN_ATTEMPTS = 3


# =========================
# REGISTER
# =========================

@router.post("/register")
def register_user(
    user: RegisterRequest
):
    try:
        account = Account(client)

        created_user = account.create(
            user_id="unique()",
            email=user.email,
            password=user.password,
            name=user.name
        )

        return {
            "message": "Registration successful",
            "user": {
                "id": created_user.id,
                "email": created_user.email,
                "name": created_user.name
            }
        }

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Registration failed. Email may already be registered or the password may be invalid."
        )


# =========================
# LOGIN
# =========================

@router.post("/login")
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends()
):
    email = form_data.username

    attempts = login_attempts.get(email, 0)

    # Temporary lock after repeated failures
    if attempts >= MAX_LOGIN_ATTEMPTS:
        raise HTTPException(
            status_code=429,
            detail="Too many failed login attempts. Please try again later."
        )

    try:
        account = Account(client)

        session = account.create_email_password_session(
            email=email,
            password=form_data.password
        )

        # Successful login resets failed attempts
        login_attempts.pop(email, None)

        return {
            "access_token": session.secret,
            "token_type": "bearer"
        }

    except Exception:
        login_attempts[email] = attempts + 1

        # Generic error intentionally used
        # so we don't reveal whether the email exists.
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )


# =========================
# MY PROFILE
# =========================

@router.get("/me")
def get_my_profile(
    current_user: str = Depends(get_current_user)
):
    try:
        user_client = Client()

        user_client.set_endpoint(APPWRITE_ENDPOINT)
        user_client.set_project(APPWRITE_PROJECT_ID)

        # The token received from the request
        # is validated by get_current_user.
        #
        # We retrieve the current user using
        # the authenticated user ID.
        from appwrite.services.users import Users

        from app.core.appwrite import client as admin_client

        users = Users(admin_client)

        user = users.get(
            user_id=current_user
        )

        return {
            "message": "Profile retrieved successfully",
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.name,
                "status": user.status
            }
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve profile"
        )


# =========================
# LOGOUT
# =========================

@router.post("/logout")
def logout_user(
    token: str = Depends(oauth2_scheme)
):
    try:
        user_client = Client()

        user_client.set_endpoint(APPWRITE_ENDPOINT)
        user_client.set_project(APPWRITE_PROJECT_ID)
        user_client.set_session(token)

        account = Account(user_client)

        account.delete_session(
            session_id="current"
        )

        return {
            "message": "Logout successful"
        }

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Unable to logout"
        )