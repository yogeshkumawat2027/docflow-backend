import csv
import io
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse, StreamingResponse
from app.core.database import SessionLocal
from app.models.result import Result

router = APIRouter()


@router.get("/export/{document_id}")
def export_result(document_id: int, format: str = Query("json", pattern="^(json|csv)$")):
	db = SessionLocal()
	try:
		result = db.query(Result).filter(Result.document_id == document_id).first()
		if not result:
			raise HTTPException(status_code=404, detail="Result not available yet")

		payload = {
			"document_id": result.document_id,
			"title": result.title,
			"category": result.category,
			"summary": result.summary,
			"keywords": result.keywords,
			"finalized": result.finalized,
		}

		if format == "json":
			return JSONResponse(content=payload)

		output = io.StringIO()
		writer = csv.DictWriter(output, fieldnames=["document_id", "title", "category", "summary", "keywords", "finalized"])
		writer.writeheader()
		writer.writerow(
			{
				**payload,
				"keywords": ",".join(payload.get("keywords") or []),
			}
		)
		output.seek(0)

		return StreamingResponse(
			iter([output.getvalue()]),
			media_type="text/csv",
			headers={"Content-Disposition": f"attachment; filename=document_{document_id}.csv"},
		)
	finally:
		db.close()


@router.get("/export/json/{document_id}")
def export_json(document_id: int):
	db = SessionLocal()
	try:
		result = db.query(Result).filter(Result.document_id == document_id).first()
		if not result:
			raise HTTPException(status_code=404, detail="Result not available yet")

		payload = {
			"document_id": result.document_id,
			"title": result.title,
			"category": result.category,
			"summary": result.summary,
			"keywords": result.keywords,
			"finalized": result.finalized,
		}

		return JSONResponse(content=payload)
	finally:
		db.close()


@router.get("/export/csv/{document_id}")
def export_csv(document_id: int):
	db = SessionLocal()
	try:
		result = db.query(Result).filter(Result.document_id == document_id).first()
		if not result:
			raise HTTPException(status_code=404, detail="Result not available yet")

		payload = {
			"document_id": result.document_id,
			"title": result.title,
			"category": result.category,
			"summary": result.summary,
			"keywords": result.keywords,
			"finalized": result.finalized,
		}

		output = io.StringIO()
		writer = csv.DictWriter(output, fieldnames=["document_id", "title", "category", "summary", "keywords", "finalized"])
		writer.writeheader()
		writer.writerow(
			{
				**payload,
				"keywords": ",".join(payload.get("keywords") or []),
			}
		)
		output.seek(0)

		return StreamingResponse(
			iter([output.getvalue()]),
			media_type="text/csv",
			headers={"Content-Disposition": f"attachment; filename=document_{document_id}.csv"},
		)
	finally:
		db.close()