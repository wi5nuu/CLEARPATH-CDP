"""CLEARPATH CDP — OCR Router."""
import uuid

from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentUser, DbSession
from app.core.logger import AuditLogger
from app.repositories.document_repository import document_repo
from app.schemas.ocr import OCRResultResponse

router = APIRouter()


@router.post("/process/{doc_id}")
async def start_ocr_process(
    doc_id: uuid.UUID,
    db: DbSession,
    current_user: CurrentUser,
) -> dict:
    """Start async Celery OCR task for a document."""
    doc = await document_repo.get(db, id=doc_id)
    if not doc or doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Document not found")
        
    if doc.status not in ["UPLOADED", "OCR_FAILED"]:
        raise HTTPException(status_code=400, detail=f"Cannot process document in status: {doc.status}")

    # Enqueue Celery task
    from app.tasks.ocr_tasks import process_document_ocr
    task = process_document_ocr.delay(str(doc_id), str(current_user.id))
    
    await AuditLogger.log(
        db, 
        action=AuditLogger.START_OCR, 
        user_id=str(current_user.id),
        resource_type="document",
        resource_id=str(doc_id)
    )

    return {"message": "OCR process started", "task_id": task.id}


@router.get("/result/{doc_id}", response_model=OCRResultResponse)
async def get_ocr_result(
    doc_id: uuid.UUID,
    db: DbSession,
    current_user: CurrentUser,
) -> OCRResultResponse:
    """Get parsed OCR result for a document."""
    doc = await document_repo.get_with_ocr(db, id=doc_id)
    if not doc or doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Document not found")
        
    if not doc.ocr_result:
        raise HTTPException(status_code=404, detail="OCR result not found")
        
    return doc.ocr_result


@router.patch("/result/{doc_id}", response_model=OCRResultResponse)
async def update_ocr_result(
    doc_id: uuid.UUID,
    updates: dict,
    db: DbSession,
    current_user: CurrentUser,
) -> OCRResultResponse:
    """Manually correct/update parsed OCR data."""
    doc = await document_repo.get_with_ocr(db, id=doc_id)
    if not doc or doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Document not found")
        
    if not doc.ocr_result:
        raise HTTPException(status_code=404, detail="OCR result not found")
        
    # Update JSONB data
    current_data = dict(doc.ocr_result.parsed_data)
    current_data.update(updates)
    
    doc.ocr_result.parsed_data = current_data
    await db.commit()
    await db.refresh(doc.ocr_result)
    
    return doc.ocr_result
