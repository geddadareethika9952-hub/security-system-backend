from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from fastapi.responses import Response
from appwrite.input_file import InputFile

from app.core.config import (
    APPWRITE_BUCKET_ID,
    APPWRITE_DATABASE_ID,
    APPWRITE_TABLE_ID
)
from app.core.dependencies import get_current_user
from app.services.file_service import storage, tables_db

import tempfile
import os


router = APIRouter(
    prefix="/files",
    tags=["Files"]
)


@router.post("/upload")
def upload_file(
    file: UploadFile = File(...),
    current_user: str = Depends(get_current_user)
):
    temp_path = None

    try:
        file_extension = os.path.splitext(file.filename)[1]

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=file_extension
        ) as temp_file:

            temp_path = temp_file.name
            temp_file.write(file.file.read())

        appwrite_file = storage.create_file(
            bucket_id=APPWRITE_BUCKET_ID,
            file_id="unique()",
            file=InputFile.from_path(temp_path)
        )

        tables_db.create_row(
            database_id=APPWRITE_DATABASE_ID,
            table_id=APPWRITE_TABLE_ID,
            row_id="unique()",
            data={
                "filename": file.filename,
                "file_path": appwrite_file.id,
                "user_id_varchar": current_user
            }
        )

        return {
            "message": "File uploaded successfully",
            "filename": file.filename,
            "file_id": appwrite_file.id,
            "user_id": current_user
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@router.get("/")
def get_files(
    current_user: str = Depends(get_current_user)
):
    try:
        result = tables_db.list_rows(
            database_id=APPWRITE_DATABASE_ID,
            table_id=APPWRITE_TABLE_ID
        )

        user_rows = []

        for row in result.rows:
            if row.data.get("user_id_varchar") == current_user:
                user_rows.append(row.data)

        return {
            "message": "Files retrieved successfully",
            "user_id": current_user,
            "files": user_rows
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.get("/{file_id}")
def download_file(
    file_id: str,
    current_user: str = Depends(get_current_user)
):
    try:
        result = tables_db.list_rows(
            database_id=APPWRITE_DATABASE_ID,
            table_id=APPWRITE_TABLE_ID
        )

        file_row = None

        for row in result.rows:
            if (
                row.data.get("file_path") == file_id
                and row.data.get("user_id_varchar") == current_user
            ):
                file_row = row.data
                break

        if file_row is None:
            raise HTTPException(
                status_code=404,
                detail="File not found or access denied"
            )

        file_data = storage.get_file_download(
            bucket_id=APPWRITE_BUCKET_ID,
            file_id=file_id
        )

        return Response(
            content=file_data,
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="{file_row["filename"]}"'
                )
            }
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.delete("/{file_id}")
def delete_file(
    file_id: str,
    current_user: str = Depends(get_current_user)
):
    try:
        result = tables_db.list_rows(
            database_id=APPWRITE_DATABASE_ID,
            table_id=APPWRITE_TABLE_ID
        )

        file_row = None
        file_row_id = None

        for row in result.rows:
            if (
                row.data.get("file_path") == file_id
                and row.data.get("user_id_varchar") == current_user
            ):
                file_row = row.data
                file_row_id = row.id
                break

        if file_row is None:
            raise HTTPException(
                status_code=404,
                detail="File not found or access denied"
            )

        storage.delete_file(
            bucket_id=APPWRITE_BUCKET_ID,
            file_id=file_id
        )

        tables_db.delete_row(
            database_id=APPWRITE_DATABASE_ID,
            table_id=APPWRITE_TABLE_ID,
            row_id=file_row_id
        )

        return {
            "message": "File deleted successfully",
            "file_id": file_id,
            "filename": file_row["filename"]
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )