from fastapi import FastAPI

from app.routes import files
from app.routes import users


app = FastAPI(
    title="Security System Appwrite API",
    version="1.0.0"
)


app.include_router(files.router)
app.include_router(users.router)


@app.get("/")
def home():
    return {
        "message": "Security System Appwrite API is running"
    }