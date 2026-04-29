from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from datetime import datetime, timezone
from app.extensions import Base


class Shoe(Base):
    """
    Katalog sepatu yang tersimpan di database.
    Data ini digunakan AI sebagai konteks ketika menjawab pertanyaan pengguna.
    """
    __tablename__ = "shoes"

    id          = Column(Integer, primary_key=True)
    name        = Column(String(100), nullable=False)
    brand       = Column(String(50), nullable=False)
    category    = Column(String(50), nullable=False)   # running, casual, formal, dll
    price       = Column(Float, nullable=False)
    description = Column(Text, nullable=False)
    created_at  = Column(DateTime, default=lambda: datetime.now(timezone.utc))
