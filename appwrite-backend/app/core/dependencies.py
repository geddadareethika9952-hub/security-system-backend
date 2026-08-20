from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from appwrite.client import Client
from appwrite.services.account import Account

from app.core.config import (
    APPWRITE_ENDPOINT,
    APPWRITE_PROJECT_ID
)

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="users/login"
)


def get_current_user(
    token: str = Depends(oauth2_scheme)
):
    try:
        user_client = Client()

        user_client.set_endpoint(APPWRITE_ENDPOINT)
        user_client.set_project(APPWRITE_PROJECT_ID)
        user_client.set_session(token)

        account = Account(user_client)

        user = account.get()

        return str(user.id)

    except Exception as e:
        print("AUTH ERROR:", repr(e))

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token"
        )