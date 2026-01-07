from sqlalchemy import Column, String, Integer,  DateTime, ForeignKey, Float
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

from core.database import Base

class Equipment(Base):
    __tablename__ = "equipment_sensor_data"

    sensor_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp = Column(DateTime, nullable=False, index=True)
    equipment_id = Column(String(50), ForeignKey("master_equipment.equipment_id"), nullable=False)
    temperature = Column(Float, nullable=False)
    vibration = Column(Float, nullable=False)
    current = Column(Float, nullable=False)
    rpm = Column(Integer, nullable=False)
    pressure = Column(Float, nullable=False)
    status = Column(Integer, nullable=False)
