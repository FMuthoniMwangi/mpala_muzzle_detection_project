from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from app.database import Base


class BiometricEmbedding(Base):
    __tablename__ = "biometric_embeddings"

    id = Column(Integer, primary_key=True, index=True)

    animal_db_id = Column(
        Integer,
        ForeignKey("animals.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    muzzle_image_id = Column(
        Integer,
        ForeignKey("muzzle_images.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True
    )

    embedding = Column(JSON, nullable=False)
    model_version = Column(String(50), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
