from pydantic import BaseModel

class FolderRequest(BaseModel):
    folder_path: str
