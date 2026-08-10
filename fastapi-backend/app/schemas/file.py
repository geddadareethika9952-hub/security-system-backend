from pydantic import BaseModel


class FileResponse(BaseModel):
    id: int
    filename: str
    file_path: str
    user_id: int

    class Config:
        from_attributes = True