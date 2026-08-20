from appwrite.services.storage import Storage
from app.core.appwrite import client
from app.core.config import APPWRITE_BUCKET_ID

storage = Storage(client)

try:
    result = storage.list_files(
        bucket_id=APPWRITE_BUCKET_ID
    )

    print("APPWRITE STORAGE CONNECTION SUCCESS")
    print("Files response:", result)

except Exception as e:
    print("APPWRITE STORAGE CONNECTION FAILED")
    print(e)