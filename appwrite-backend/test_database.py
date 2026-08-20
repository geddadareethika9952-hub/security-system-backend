from appwrite.services.tables_db import TablesDB
from app.core.appwrite import client
from app.core.config import (
    APPWRITE_DATABASE_ID,
    APPWRITE_TABLE_ID
)

tables_db = TablesDB(client)

try:
    result = tables_db.list_rows(
        database_id=APPWRITE_DATABASE_ID,
        table_id=APPWRITE_TABLE_ID
    )

    print("APPWRITE DATABASE CONNECTION SUCCESS")
    print("Rows response:", result)

except Exception as e:
    print("APPWRITE DATABASE CONNECTION FAILED")
    print(e)