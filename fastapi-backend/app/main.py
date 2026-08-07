from fastapi import FastAPI
from app.database import engine

app = FastAPI()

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