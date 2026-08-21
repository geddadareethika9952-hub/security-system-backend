from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import files
from app.routes import users


app = FastAPI(
    title="Security System Appwrite API",
    version="1.0.0"
)


# Allow the provided index.html test client
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(files.router)
app.include_router(users.router)


@app.get("/")
def home():
    return {
        "message": "Security System Appwrite API is running"
    }