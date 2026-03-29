from sqlalchemy import Column, Integer, String, JSON, Boolean, ForeignKey, DateTime
from datetime import datetime
from app.core.database import Base

class Result(Base):
    __tablename__ = "results"

    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    title = Column(String)
    category = Column(String)
    summary = Column(String)
    keywords = Column(JSON)
    finalized = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)