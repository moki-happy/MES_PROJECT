from sqlalchemy import Column, String, Integer, Date, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
from core.database import Base

class MasterCat(Base):
    __tablename__ = "master_cats"
    
    cat_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cat_name = Column(String(100), nullable=False)
    cat_spec = Column(String(200), nullable=True)