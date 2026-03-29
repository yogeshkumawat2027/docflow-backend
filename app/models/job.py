from sqlalchemy import Column, Integer, String, ForeignKey
from app.core.database import Base

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    status = Column(String)
    progress = Column(Integer, default=0)
    error = Column(String, nullable=True)