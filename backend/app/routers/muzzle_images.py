import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.animal import Animal
from app.models.muzzle_image import MuzzleImage

router = APIRouter(prefix="/animals", tags=["Muzzle Images"])

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads" / "muzzles"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
}
MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_FILES = 20




@router.get("/images/counts")
def get_animal_image_counts(db: Session = Depends(get_db)):
    rows = (
        db.query(Animal.animal_id, func.count(MuzzleImage.id))
        .outerjoin(MuzzleImage, MuzzleImage.animal_db_id == Animal.id)
        .group_by(Animal.id, Animal.animal_id)
        .all()
    )

    return {
        str(animal_id): count
        for animal_id, count in rows
    }

@router.post("/{animal_id}/images")
async def upload_muzzle_images(
    animal_id: str,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    animal = db.query(Animal).filter(
        Animal.animal_id == animal_id.strip().upper()
    ).first()

    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found.")

    if not files or len(files) > MAX_FILES:
        raise HTTPException(
            status_code=400,
            detail=f"Upload between 1 and {MAX_FILES} images."
        )

    saved_paths = []
    records = []

    try:
        for upload in files:
            extension = ALLOWED_TYPES.get(upload.content_type)

            if not extension:
                raise HTTPException(
                    status_code=400,
                    detail="Only JPG and PNG images are accepted."
                )

            stored_name = f"{uuid.uuid4().hex}{extension}"
            destination = UPLOAD_DIR / stored_name
            size = 0

            with destination.open("wb") as output:
                while True:
                    chunk = await upload.read(1024 * 1024)
                    if not chunk:
                        break

                    size += len(chunk)
                    if size > MAX_FILE_SIZE:
                        raise HTTPException(
                            status_code=400,
                            detail=f"{upload.filename} exceeds the 10 MB limit."
                        )

                    output.write(chunk)

            saved_paths.append(destination)

            record = MuzzleImage(
                animal_db_id=animal.id,
                original_filename=Path(upload.filename or "image").name,
                stored_filename=stored_name,
                file_path=f"muzzles/{stored_name}",
                content_type=upload.content_type,
                file_size=size,
            )
            records.append(record)

        db.add_all(records)
        db.commit()

    except Exception:
        db.rollback()
        for path in saved_paths:
            path.unlink(missing_ok=True)
        raise

    return {
        "message": "Muzzle images uploaded successfully.",
        "animal_id": animal.animal_id,
        "images": [
            {
                "id": record.id,
                "filename": record.original_filename,
                "url": f"/uploads/muzzles/{record.stored_filename}",
                "file_size": record.file_size,
            }
            for record in records
        ],
    }


@router.get("/{animal_id}/images")
def get_muzzle_images(
    animal_id: str,
    db: Session = Depends(get_db),
):
    animal = db.query(Animal).filter(
        Animal.animal_id == animal_id.strip().upper()
    ).first()

    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found.")

    images = db.query(MuzzleImage).filter(
        MuzzleImage.animal_db_id == animal.id
    ).order_by(MuzzleImage.created_at.desc()).all()

    return [
        {
            "id": image.id,
            "filename": image.original_filename,
            "url": f"/uploads/muzzles/{image.stored_filename}",
            "file_size": image.file_size,
            "created_at": image.created_at,
        }
        for image in images
    ]
