from pathlib import Path
from app.database import SessionLocal
from app.models.muzzle_image import MuzzleImage
from app.models.biometric_embedding import BiometricEmbedding
from app.services.identification import MuzzleIdentificationService

UPLOAD_ROOT = Path(__file__).resolve().parent / "uploads"
MODEL_VERSION = "triplet_resnet50_v1"
BATCH_SIZE = 50

service = MuzzleIdentificationService()
db = SessionLocal()

processed = 0
skipped = 0
failed = []

try:
    records = db.query(MuzzleImage).order_by(MuzzleImage.id).all()

    existing_ids = {
        row[0] for row in db.query(
            BiometricEmbedding.muzzle_image_id
        ).all()
    }

    total = len(records)
    print(f"Total images: {total}")
    print(f"Already embedded: {len(existing_ids)}")

    for index, record in enumerate(records, start=1):
        if record.id in existing_ids:
            skipped += 1
            continue

        image_path = UPLOAD_ROOT / record.file_path

        if not image_path.is_file():
            failed.append((record.id, "File missing"))
            continue

        try:
            vector = service.create_embedding_from_crop(image_path)

            db.add(BiometricEmbedding(
                animal_db_id=record.animal_db_id,
                muzzle_image_id=record.id,
                embedding=vector.tolist(),
                model_version=MODEL_VERSION
            ))

            processed += 1

            if processed % BATCH_SIZE == 0:
                db.commit()
                print(f"Processed {processed} new embeddings | Checked {index}/{total}")

        except Exception as exc:
            db.rollback()
            failed.append((record.id, str(exc)))

    db.commit()

    print("\nEMBEDDING GENERATION COMPLETE")
    print("New embeddings:", processed)
    print("Already existing:", skipped)
    print("Failed:", len(failed))

    for item in failed[:30]:
        print("FAILED:", item)

finally:
    db.close()
