from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class Animal(Base):
    __tablename__ = "animals"

    id = Column(Integer, primary_key=True, index=True)
    animal_id = Column(String(30), unique=True, index=True, nullable=False)
    farm_id = Column(Integer, nullable=True)
    sex = Column(String(10), nullable=False)
    breed = Column(String(100), nullable=True)
    date_of_birth = Column(Date, nullable=True)
    status = Column(String(30), default="active")
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
