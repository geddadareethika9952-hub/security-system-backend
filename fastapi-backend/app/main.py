from fastapi import FastAPI
from app.database import engine, Base
from app.models.user import User
from app.routes.users import router as users_router


app = FastAPI(
    title="Security System API",
    description="Backend API for the Security System",
    version="1.0.0"
)



Base.metadata.create_all(bind=engine)



app.include_router(users_router)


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