from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.file import File
from app.schemas.file import FileResponse
from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/files",
    tags=["Files"]
)


@router.get("/", response_model=list[FileResponse])
def get_my_files(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.username == current_user
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    files = db.query(File).filter(
        File.user_id == user.id
    ).all()

    return files


@router.get("/{file_id}", response_model=FileResponse)
def get_file(
    file_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.username == current_user
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    file = db.query(File).filter(
        File.id == file_id,
        File.user_id == user.id
    ).first()

    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    return file