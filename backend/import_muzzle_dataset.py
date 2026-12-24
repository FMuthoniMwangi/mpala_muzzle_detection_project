import zipfile
from pathlib import Path

from app.database import SessionLocal
from app.models.animal import Animal
from app.models.muzzle_image import MuzzleImage

ARCHIVE = Path.home() / "Downloads" / "final" / "final" / "crops_aligned.zip"
UPLOAD_DIR = Path(__file__).resolve().parent / "uploads" / "muzzles"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

db = SessionLocal()
imported = 0
skipped = 0

try:
    animals = {
        str(animal.animal_id): animal
        for animal in db.query(Animal).all()
    }

    existing = {
        image.stored_filename
        for image in db.query(MuzzleImage.stored_filename).all()
    }

    with zipfile.ZipFile(ARCHIVE, "r") as archive:
        entries = [
            entry for entry in archive.infolist()
            if entry.filename.lower().endswith((".jpg", ".jpeg", ".png"))
            and "/" in entry.filename
        ]

        for index, entry in enumerate(entries, start=1):
            parts = entry.filename.split("/")
            animal_id = parts[0]
            original_name = Path(parts[-1]).name

            animal = animals.get(animal_id)

            if animal is None:
                print(f"SKIPPED — unknown animal: {animal_id}")
                skipped += 1
                continue

            stored_name = f"{animal_id}_{original_name}"
            destination = UPLOAD_DIR / stored_name

            if stored_name in existing:
                skipped += 1
                continue

            with archive.open(entry) as source, destination.open("wb") as target:
                while chunk := source.read(1024 * 1024):
                    target.write(chunk)

            record = MuzzleImage(
                animal_db_id=animal.id,
                original_filename=original_name,
                stored_filename=stored_name,
                file_path=f"muzzles/{stored_name}",
                content_type="image/png" if original_name.lower().endswith(".png") else "image/jpeg",
                file_size=destination.stat().st_size,
            )

            db.add(record)
            existing.add(stored_name)
            imported += 1

            if imported % 250 == 0:
                db.commit()
                print(f"Imported {imported}/{len(entries)} images...")

    db.commit()

    print("\nIMPORT COMPLETE")
    print("Imported:", imported)
    print("Skipped:", skipped)
    print("Database image records:", db.query(MuzzleImage).count())

except Exception:
    db.rollback()
    raise

finally:
    db.close()
