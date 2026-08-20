from app.services.file_service import upload_file

try:
    result = upload_file(
        "test_upload.txt",
        "unique()"
    )

    print("FILE UPLOAD SUCCESS")
    print("Uploaded file:", result)

except Exception as e:
    print("FILE UPLOAD FAILED")
    print(e)