from pydantic import BaseModel, ConfigDict


class FileResponse(BaseModel):
    id: int
    filename: str
    file_path: str
    user_id: int

    model_config = ConfigDict(from_attributes=True)