from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func

from app.database import Base


class IdentificationLog(Base):
    __tablename__ = "identification_logs"

    id = Column(Integer, primary_key=True, index=True)

    suggested_animal_db_id = Column(
        Integer,
        ForeignKey("animals.id", ondelete="SET NULL"),
        nullable=True
    )

    confirmed_animal_db_id = Column(
        Integer,
        ForeignKey("animals.id", ondelete="SET NULL"),
        nullable=True
    )

    candidates = Column(JSON, nullable=False)
    best_distance = Column(Float, nullable=True)
    detection_confidence = Column(Float, nullable=True)
    alignment_angle = Column(Float, nullable=True)

    status = Column(String(30), nullable=False)
    decision = Column(String(30), nullable=True)

    query_image_path = Column(String(500), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
