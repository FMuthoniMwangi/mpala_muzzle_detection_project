from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app.models.animal import Animal
from app.models.muzzle_image import MuzzleImage
from app.models.biometric_embedding import BiometricEmbedding
from app.models.identification_log import IdentificationLog
from app.routers.animals import router as animals_router
from app.routers.muzzle_images import router as muzzle_images_router
from app.routers.identify import router as identify_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="MPALA API",
    description="Muzzle Pattern Analysis and Livestock Authentication",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_ROOT = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_ROOT)), name="uploads")

app.include_router(animals_router)
app.include_router(muzzle_images_router)


@app.get("/")
def root():
    return {"message": "Welcome to MPALA API", "status": "running"}


@app.get("/health")
def health_check():
    return {"status": "healthy", "application": "MPALA"}

app.include_router(identify_router)

