import tempfile
import uuid
from pathlib import Path

import numpy as np
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.database import SessionLocal
from app.models.biometric_embedding import BiometricEmbedding
from app.models.animal import Animal
from app.models.identification_log import IdentificationLog
from app.services.identification import MuzzleIdentificationService

router = APIRouter(prefix="/identify", tags=["Identification"])

MODEL_VERSION = "triplet_resnet50_v1"
DISTANCE_THRESHOLD = 0.805509
AMBIGUITY_MARGIN = 0.05

identification_service = MuzzleIdentificationService()
IDENTIFICATION_UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads" / "identifications"
IDENTIFICATION_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/")
async def identify_animal(file: UploadFile = File(...)):
    if file.content_type not in ("image/jpeg", "image/png"):
        raise HTTPException(
            status_code=400,
            detail="Only JPEG and PNG images are supported."
        )

    contents = await file.read()

    if not contents:
        raise HTTPException(status_code=400, detail="The uploaded image is empty.")

    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image exceeds the 10MB limit.")

    suffix = ".png" if file.content_type == "image/png" else ".jpg"

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temp:
        temp.write(contents)
        temp_path = Path(temp.name)

    db = SessionLocal()

    try:
        result = identification_service.create_embedding(temp_path)
        query_vector = result["embedding"]

        records = (
            db.query(BiometricEmbedding)
            .filter(BiometricEmbedding.model_version == MODEL_VERSION)
            .all()
        )

        if not records:
            raise HTTPException(
                status_code=503,
                detail="No reference embeddings are available."
            )

        animal_codes = {
            animal_db_id: animal_id
            for animal_db_id, animal_id in db.query(
                Animal.id, Animal.animal_id
            ).all()
        }

        animal_distances = {}

        for record in records:
            reference = np.asarray(record.embedding, dtype=np.float32)

            if reference.shape != query_vector.shape:
                continue

            distance = float(np.linalg.norm(query_vector - reference))
            animal_db_id = record.animal_db_id

            if (
                animal_db_id not in animal_distances
                or distance < animal_distances[animal_db_id]
            ):
                animal_distances[animal_db_id] = distance

        if not animal_distances:
            raise HTTPException(
                status_code=500,
                detail="No compatible reference embeddings were found."
            )

        ranked = sorted(
            animal_distances.items(),
            key=lambda item: item[1]
        )

        candidates = [
            {
                "animal_id": animal_codes.get(db_id, "Unknown"),
                "distance": round(distance, 6)
            }
            for db_id, distance in ranked[:5]
        ]

        best_db_id, best_distance = ranked[0]

        if best_distance > DISTANCE_THRESHOLD:
            status = "unknown"
            needs_review = True
        elif (
            len(ranked) > 1
            and (ranked[1][1] - best_distance) < AMBIGUITY_MARGIN
        ):
            status = "uncertain"
            needs_review = True
        else:
            status = "match"
            needs_review = False

        detection_confidence = float(result["detection_confidence"])
        alignment_angle = float(result["alignment_angle"])

        log = IdentificationLog(
            suggested_animal_db_id=best_db_id,
            candidates=candidates,
            best_distance=best_distance,
            detection_confidence=detection_confidence,
            alignment_angle=alignment_angle,
            status=status,
            decision=None
        )

        db.add(log)
        db.commit()
        db.refresh(log)

        return {
            "log_id": log.id,
            "status": status,
            "needs_review": needs_review,
            "best_candidate": candidates[0],
            "candidates": candidates,
            "detection_confidence": round(detection_confidence, 4),
            "alignment_angle": round(alignment_angle, 2),
            "distance_threshold": DISTANCE_THRESHOLD,
            "message": {
                "match": "A potential registered animal match was found.",
                "uncertain": "Possible match found. Manual verification is required.",
                "unknown": "No registered animal matched the reference threshold."
            }[status]
        }

    except HTTPException:
        db.rollback()
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        db.close()
        temp_path.unlink(missing_ok=True)

from datetime import datetime, timezone
from typing import Literal, Optional

from fastapi import HTTPException
from pydantic import BaseModel

class ReviewRequest(BaseModel):
    decision: Literal["confirmed_match", "no_match"]
    animal_id: Optional[str] = None


@router.post("/{log_id}/review")
def review_identification(log_id: int, review: ReviewRequest):
    db = SessionLocal()

    try:
        log = db.query(IdentificationLog).filter(
            IdentificationLog.id == log_id
        ).first()

        if not log:
            raise HTTPException(status_code=404, detail="Identification record not found.")

        if log.decision is not None:
            raise HTTPException(status_code=409, detail="This identification has already been reviewed.")

        if review.decision == "confirmed_match":
            if not review.animal_id:
                raise HTTPException(status_code=400, detail="Animal ID is required.")

            animal = db.query(Animal).filter(
                Animal.animal_id == review.animal_id
            ).first()

            if not animal:
                raise HTTPException(status_code=404, detail="Animal not found.")

            log.confirmed_animal_db_id = animal.id
        else:
            log.confirmed_animal_db_id = None

        log.decision = review.decision
        log.reviewed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(log)

        return {
            "message": "Identification review saved.",
            "log_id": log.id,
            "decision": log.decision,
            "confirmed_animal_id": review.animal_id if review.decision == "confirmed_match" else None
        }

    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not save identification review.")
    finally:
        db.close()

@router.get("/history")
def get_identification_history():
    db = SessionLocal()

    try:
        logs = (
            db.query(IdentificationLog)
            .order_by(IdentificationLog.created_at.desc())
            .all()
        )

        animal_codes = {
            animal.id: animal.animal_id
            for animal in db.query(Animal).all()
        }

        return [
            {
                "log_id": log.id,
                "status": log.status,
                "decision": log.decision,
                "suggested_animal_id": animal_codes.get(
                    log.suggested_animal_db_id
                ),
                "confirmed_animal_id": animal_codes.get(
                    log.confirmed_animal_db_id
                ),
                "candidates": log.candidates,
                "best_distance": log.best_distance,
                "detection_confidence": log.detection_confidence,
                "alignment_angle": log.alignment_angle,
                "query_image_path": log.query_image_path,
                "created_at": log.created_at,
                "reviewed_at": log.reviewed_at
            }
            for log in logs
        ]

    finally:
        db.close()

