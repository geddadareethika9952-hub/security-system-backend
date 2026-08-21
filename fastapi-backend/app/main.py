from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.models.user import User
from app.models.file import File

from app.routes.users import router as users_router
from app.routes.files import router as files_router


app = FastAPI()


# Allow the provided index.html test client
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Connect routers
app.include_router(users_router)
app.include_router(files_router)


@app.get("/")
def home():
    return {
        "message": "Security System Backend Running"
    }


@app.get("/database-test")
def database_test():
    try:
        with engine.connect() as connection:
            return {
                "database": "Connected Successfully"
            }
    except Exception as e:
        return {
            "database": "Connection Failed",
            "error": str(e)
        }