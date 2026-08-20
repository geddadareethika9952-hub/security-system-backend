from app.services.file_service import list_files, list_file_metadata

try:
    files = list_files()
    print("STORAGE SERVICE SUCCESS")
    print("Files:", files)

    metadata = list_file_metadata()
    print("DATABASE SERVICE SUCCESS")
    print("Metadata:", metadata)

except Exception as e:
    print("SERVICE TEST FAILED")
    print(e)