from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.core.database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True)
    filename = Column(String)
    file_path = Column(String)
    status = Column(String, default="queued")
    created_at = Column(DateTime, default=datetime.utcnow)