from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import upload, progress, retry, export, document

app = FastAPI()

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "message": "Document Processing API is running",
        "upload_endpoint": "/upload",
        "docs": "/docs",
    }

app.include_router(upload.router)
app.include_router(progress.router)
app.include_router(retry.router)
app.include_router(document.router)
app.include_router(export.router)