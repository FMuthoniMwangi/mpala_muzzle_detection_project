import csv
import re
from pathlib import Path

from app.database import SessionLocal
from app.models.animal import Animal

csv_path = Path(__file__).parent.parent / "results" / "per_cow_metrics.csv"

db = SessionLocal()
imported = 0
skipped = 0

try:
    with open(csv_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            animal_id = row["animal_id"].strip().upper()

            if not re.fullmatch(r"(?:\d{1,4}|[A-Z]{1,3}\d{1,4})", animal_id):
                print(f"Skipped invalid ID: {animal_id}")
                skipped += 1
                continue

            existing = db.query(Animal).filter(
                Animal.animal_id == animal_id
            ).first()

            if existing:
                skipped += 1
                continue

            sex = "male" if animal_id.isdigit() else "female"

            notes = (
                "Research dataset record. "
                f"Training images: {row['train_images']}. "
                f"Test images: {row['test_images']}."
            )

            animal = Animal(
                animal_id=animal_id,
                sex=sex,
                notes=notes,
            )

            db.add(animal)
            imported += 1

    db.commit()

    print("\nImport completed.")
    print(f"New animals imported: {imported}")
    print(f"Existing or skipped records: {skipped}")
    print(f"Total research records in CSV: 242")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
