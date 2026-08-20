from app.services.file_service import create_file_metadata

try:
    result = create_file_metadata(
        filename="test_upload.txt",
        file_path="6a79c92c52bcac49577c",
        user_id="test-user-1"
    )

    print("FILE METADATA CREATION SUCCESS")
    print("Metadata:", result)

except Exception as e:
    print("FILE METADATA CREATION FAILED")
    print(e)