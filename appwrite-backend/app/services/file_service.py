from appwrite.services.storage import Storage
from appwrite.services.tables_db import TablesDB
from appwrite.input_file import InputFile

from app.core.appwrite import client
from app.core.config import (
    APPWRITE_BUCKET_ID,
    APPWRITE_DATABASE_ID,
    APPWRITE_TABLE_ID,
)

storage = Storage(client)
tables_db = TablesDB(client)


def list_files():
    return storage.list_files(
        bucket_id=APPWRITE_BUCKET_ID
    )


def list_file_metadata():
    return tables_db.list_rows(
        database_id=APPWRITE_DATABASE_ID,
        table_id=APPWRITE_TABLE_ID
    )


def upload_file(file_path, file_id):
    result = storage.create_file(
        bucket_id=APPWRITE_BUCKET_ID,
        file_id=file_id,
        file=InputFile.from_path(file_path)
    )

    return result


def create_file_metadata(
    filename,
    file_path,
    user_id
):
    result = tables_db.create_row(
        database_id=APPWRITE_DATABASE_ID,
        table_id=APPWRITE_TABLE_ID,
        row_id="unique()",
        data={
            "filename": filename,
            "file_path": file_path,
            "user_id_varchar": user_id
        }
    )

    return result
