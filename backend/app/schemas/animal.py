from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class AnimalCreate(BaseModel):
    animal_id: str = Field(min_length=1, max_length=30)
    sex: str
    breed: Optional[str] = None
    date_of_birth: Optional[date] = None
    notes: Optional[str] = None


class AnimalResponse(BaseModel):
    id: int
    animal_id: str
    sex: str
    breed: Optional[str]
    date_of_birth: Optional[date]
    status: str
    notes: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
