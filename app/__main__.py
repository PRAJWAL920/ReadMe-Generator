import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.agents import process_folder

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class FolderRequest(BaseModel):
    folder_path: str


@app.post("/process-folder")
def process(request: FolderRequest):
    return process_folder(request.folder_path)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
