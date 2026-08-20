import os
from pathlib import Path

from dotenv import load_dotenv


# =========================
# LOAD APPWRITE .ENV
# =========================

BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE)


# =========================
# APPWRITE CONFIGURATION
# =========================

APPWRITE_ENDPOINT = os.getenv("APPWRITE_ENDPOINT")
APPWRITE_PROJECT_ID = os.getenv("APPWRITE_PROJECT_ID")
APPWRITE_API_KEY = os.getenv("APPWRITE_API_KEY")

APPWRITE_DATABASE_ID = os.getenv("APPWRITE_DATABASE_ID")
APPWRITE_TABLE_ID = os.getenv("APPWRITE_TABLE_ID")
APPWRITE_BUCKET_ID = os.getenv("APPWRITE_BUCKET_ID")


# =========================
# VALIDATE CONFIGURATION
# =========================

required_settings = {
    "APPWRITE_ENDPOINT": APPWRITE_ENDPOINT,
    "APPWRITE_PROJECT_ID": APPWRITE_PROJECT_ID,
    "APPWRITE_API_KEY": APPWRITE_API_KEY,
    "APPWRITE_DATABASE_ID": APPWRITE_DATABASE_ID,
    "APPWRITE_TABLE_ID": APPWRITE_TABLE_ID,
    "APPWRITE_BUCKET_ID": APPWRITE_BUCKET_ID,
}


missing_settings = [
    key
    for key, value in required_settings.items()
    if not value
]


if missing_settings:
    raise ValueError(
        "Missing Appwrite environment variables: "
        + ", ".join(missing_settings)
        + f"\nExpected .env file at: {ENV_FILE}"
    )