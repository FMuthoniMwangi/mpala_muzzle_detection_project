from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.animal import Animal
from app.schemas.animal import AnimalCreate, AnimalResponse

router = APIRouter(prefix="/animals", tags=["Animals"])


@router.post("/", response_model=AnimalResponse, status_code=201)
def register_animal(animal_data: AnimalCreate, db: Session = Depends(get_db)):
    animal_id = animal_data.animal_id.strip().upper()

    existing = db.query(Animal).filter(
        Animal.animal_id == animal_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="An animal with this ID already exists."
        )

    if animal_data.sex.lower() not in ["male", "female"]:
        raise HTTPException(
            status_code=422,
            detail="Sex must be male or female."
        )

    animal = Animal(
        animal_id=animal_id,
        sex=animal_data.sex.lower(),
        breed=animal_data.breed,
        date_of_birth=animal_data.date_of_birth,
        notes=animal_data.notes,
    )

    db.add(animal)
    db.commit()
    db.refresh(animal)

    return animal


@router.get("/", response_model=list[AnimalResponse])
def get_animals(db: Session = Depends(get_db)):
    return db.query(Animal).order_by(Animal.created_at.desc()).all()


@router.get("/{animal_id}", response_model=AnimalResponse)
def get_animal(animal_id: str, db: Session = Depends(get_db)):
    animal = db.query(Animal).filter(
        Animal.animal_id == animal_id.upper()
    ).first()

    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found.")

    return animal
