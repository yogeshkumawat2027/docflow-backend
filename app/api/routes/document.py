from typing import List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.database import SessionLocal
from app.models.document import Document
from app.models.result import Result

router = APIRouter()


class ResultUpdateRequest(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    summary: Optional[str] = None
    keywords: Optional[List[str]] = None


@router.get("/documents")
def list_documents():
    db = SessionLocal()
    try:
        docs = db.query(Document).all()
        return [
            {
                "id": doc.id,
                "filename": doc.filename,
                "file_path": doc.file_path,
                "status": doc.status,
                "created_at": doc.created_at,
            }
            for doc in docs
        ]
    finally:
        db.close()


@router.get("/documents/{document_id}")
def get_document(document_id: int):
    db = SessionLocal()
    try:
        doc = db.get(Document, document_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        return {
            "id": doc.id,
            "filename": doc.filename,
            "file_path": doc.file_path,
            "status": doc.status,
            "created_at": doc.created_at,
        }
    finally:
        db.close()


@router.get("/documents/{document_id}/result")
def get_result(document_id: int):
    db = SessionLocal()
    try:
        doc = db.get(Document, document_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        result = db.query(Result).filter(Result.document_id == document_id).first()
        if not result:
            raise HTTPException(status_code=404, detail="Result not available yet")

        return {
            "id": result.id,
            "document_id": result.document_id,
            "title": result.title,
            "category": result.category,
            "summary": result.summary,
            "keywords": result.keywords,
            "finalized": result.finalized,
            "created_at": result.created_at.isoformat() if result.created_at else None,
            "updated_at": result.updated_at.isoformat() if result.updated_at else None,
        }
    finally:
        db.close()


@router.patch("/documents/{document_id}/result")
def update_result(document_id: int, payload: ResultUpdateRequest):
    db = SessionLocal()
    try:
        result = db.query(Result).filter(Result.document_id == document_id).first()
        if not result:
            raise HTTPException(status_code=404, detail="Result not available yet")

        if result.finalized:
            raise HTTPException(status_code=409, detail="Result already finalized")

        updates = payload.model_dump(exclude_unset=True)
        for field, value in updates.items():
            setattr(result, field, value)

        db.commit()
        db.refresh(result)

        return {
            "message": "result updated",
            "result": {
                "id": result.id,
                "document_id": result.document_id,
                "title": result.title,
                "category": result.category,
                "summary": result.summary,
                "keywords": result.keywords,
                "finalized": result.finalized,
                "created_at": result.created_at.isoformat() if result.created_at else None,
                "updated_at": result.updated_at.isoformat() if result.updated_at else None,
            },
        }
    finally:
        db.close()


@router.post("/documents/{document_id}/finalize")
def finalize_result(document_id: int):
    db = SessionLocal()
    try:
        doc = db.get(Document, document_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        result = db.query(Result).filter(Result.document_id == document_id).first()
        if not result:
            raise HTTPException(status_code=404, detail="Result not available yet")

        result.finalized = True
        doc.status = "finalized"
        db.commit()
        db.refresh(result)

        return {
            "id": result.id,
            "document_id": result.document_id,
            "title": result.title,
            "category": result.category,
            "summary": result.summary,
            "keywords": result.keywords,
            "finalized": result.finalized,
            "created_at": result.created_at.isoformat() if result.created_at else None,
            "updated_at": result.updated_at.isoformat() if result.updated_at else None,
        }
    finally:
        db.close()
