from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    blacklist_token
)
from app.core.dependencies import get_current_user, oauth2_scheme

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

# Simple in-memory login attempt tracking
login_attempts = {}

MAX_LOGIN_ATTEMPTS = 3


@router.post(
    "/register",
    response_model=UserResponse
)
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    existing_username = db.query(User).filter(
        User.username == user.username
    ).first()

    if existing_username:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    existing_email = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    hashed_password = hash_password(
        user.password
    )

    new_user = User(
        username=user.username,
        email=user.email,
        password_hash=hashed_password,
        is_active=True
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@router.post("/login")
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    username = form_data.username

    # Check whether this username is already locked
    attempts = login_attempts.get(username, 0)

    if attempts >= MAX_LOGIN_ATTEMPTS:
        raise HTTPException(
            status_code=429,
            detail="Too many failed login attempts. Account temporarily locked."
        )

    existing_user = db.query(User).filter(
        User.username == username
    ).first()

    # Invalid username
    if not existing_user:
        login_attempts[username] = attempts + 1

        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    # Invalid password
    if not verify_password(
        form_data.password,
        existing_user.password_hash
    ):
        login_attempts[username] = attempts + 1

        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    # Successful login resets failed attempts
    login_attempts.pop(username, None)

    access_token = create_access_token(
        data={
            "sub": existing_user.username
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.post("/logout")
def logout_user(
    token: str = Depends(oauth2_scheme),
    current_user: str = Depends(get_current_user)
):
    blacklist_token(token)

    return {
        "message": "Logout successful"
    }


@router.get("/me")
def get_me(
    current_user: str = Depends(get_current_user)
):
    return {
        "username": current_user,
        "message": "You are authenticated successfully"
    }