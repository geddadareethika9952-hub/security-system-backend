from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File as FastAPIFile,
    status
)
from fastapi.responses import FileResponse as FastAPIFileResponse

from sqlalchemy.orm import Session

import os
import shutil
import uuid

from app.database import get_db
from app.models.user import User
from app.models.file import File as FileModel
from app.schemas.file import FileResponse
from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/files",
    tags=["Files"]
)


# =========================
# STORAGE CONFIGURATION
# =========================

BASE_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        ".."
    )
)

STORAGE_DIR = os.path.join(
    BASE_DIR,
    "storage"
)

os.makedirs(
    STORAGE_DIR,
    exist_ok=True
)


# =========================
# ALLOWED FILE TYPES
# =========================

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".txt",
    ".jpg",
    ".jpeg",
    ".png",
    ".doc",
    ".docx"
}


# =========================
# UPLOAD FILE
# =========================

@router.post("/upload")
def upload_file(
    uploaded_file: UploadFile = FastAPIFile(...),
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find logged-in user
    user = db.query(User).filter(
        User.username == current_user
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Check filename
    if not uploaded_file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required"
        )

    # Remove any directory information from filename
    original_filename = os.path.basename(
        uploaded_file.filename
    )

    # Get extension
    file_extension = os.path.splitext(
        original_filename
    )[1].lower()

    # Check allowed extension
    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type"
        )

    # Generate unique physical filename
    unique_filename = (
        f"{uuid.uuid4()}{file_extension}"
    )

    file_path = os.path.join(
        STORAGE_DIR,
        unique_filename
    )

    # Save physical file
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(
                uploaded_file.file,
                buffer
            )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"File upload failed: {str(e)}"
        )

    # Save file information in database
    new_file = FileModel(
        filename=original_filename,
        file_path=file_path,
        user_id=user.id
    )

    try:
        db.add(new_file)
        db.commit()
        db.refresh(new_file)

    except Exception as e:
        db.rollback()

        # Delete physical file if database save fails
        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not save file information: {str(e)}"
        )

    return {
        "message": "File uploaded successfully",
        "id": new_file.id,
        "filename": new_file.filename,
        "user_id": new_file.user_id
    }


# =========================
# GET MY FILES
# =========================

@router.get(
    "/",
    response_model=list[FileResponse]
)
def get_my_files(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find logged-in user
    user = db.query(User).filter(
        User.username == current_user
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Return only files belonging to logged-in user
    files = db.query(FileModel).filter(
        FileModel.user_id == user.id
    ).all()

    return files


# =========================
# GET SINGLE FILE DETAILS
# =========================

@router.get(
    "/{file_id}",
    response_model=FileResponse
)
def get_file(
    file_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find logged-in user
    user = db.query(User).filter(
        User.username == current_user
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Find file
    file_record = db.query(FileModel).filter(
        FileModel.id == file_id
    ).first()

    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    # Check ownership
    if file_record.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this file"
        )

    return file_record


# =========================
# DOWNLOAD FILE
# =========================

@router.get(
    "/{file_id}/download"
)
def download_file(
    file_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find logged-in user
    user = db.query(User).filter(
        User.username == current_user
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Find file by ID
    file_record = db.query(FileModel).filter(
        FileModel.id == file_id
    ).first()

    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    # IMPORTANT:
    # Prevent one user from downloading another user's file
    if file_record.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to download this file"
        )

    # Check physical file exists
    if not os.path.isfile(file_record.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Physical file not found"
        )

    # Return actual file
    return FastAPIFileResponse(
        path=file_record.file_path,
        filename=file_record.filename
    )


# =========================
# DELETE FILE
# =========================

@router.delete("/{file_id}")
def delete_file(
    file_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find logged-in user
    user = db.query(User).filter(
        User.username == current_user
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Find file
    file_record = db.query(FileModel).filter(
        FileModel.id == file_id
    ).first()

    if not file_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )

    # Check ownership
    if file_record.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this file"
        )

    # Delete physical file
    if os.path.exists(file_record.file_path):
        try:
            os.remove(file_record.file_path)

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Could not delete physical file: {str(e)}"
            )

    # Delete database record
    db.delete(file_record)
    db.commit()

    return {
        "message": "File deleted successfully",
        "file_id": file_id
    }