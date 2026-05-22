from sqlalchemy import Column, String, Boolean, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from geoalchemy2 import Geography
import uuid

from app.database import Base


class Shop(Base):
    __tablename__ = "shops"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False)
    category = Column(String(50), nullable=False, index=True)
    location = Column(Geography(geometry_type="POINT", srid=4326), nullable=False, index=True)
    address = Column(Text, nullable=True)
    pincode = Column(String(10), nullable=True, index=True)
    phone = Column(String(15), nullable=True)
    is_open = Column(Boolean, default=True)
    verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<Shop {self.name} - {self.category}>"
