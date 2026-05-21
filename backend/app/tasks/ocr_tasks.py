"""CLEARPATH CDP — Background OCR Tasks."""
import asyncio
import uuid

import structlog

from app.core.database import DatabaseManager
from app.core.logger import AuditLogger
from app.repositories.document_repository import document_repo
from app.repositories.user_repository import user_repo
from app.services.notification_service import notification_service
from app.services.ocr_service import OCRService
from app.tasks.celery_app import celery_app

log = structlog.get_logger(__name__)


async def _process_ocr(document_id: str, user_id: str) -> None:
    """Async core logic for OCR processing."""
    # Ensure DB is initialized (Celery worker context)
    if DatabaseManager._engine is None:
        await DatabaseManager.init()

    factory = DatabaseManager.get_session_factory()
    async with factory() as db:
        try:
            doc_uuid = uuid.UUID(document_id)
            user_uuid = uuid.UUID(user_id)
            
            # Fetch document
            doc = await document_repo.get(db, id=doc_uuid)
            if not doc:
                log.error("ocr_doc_not_found", doc_id=document_id)
                return

            # Update status to processing
            await document_repo.update(db, db_obj=doc, obj_in={"status": "OCR_PROCESSING"})
            await notification_service.send_ocr_progress(str(user_id), document_id, 20, "Extracting text")

            # Run OCR
            ocr_service = OCRService()
            extracted_texts = []
            
            if doc.file_type == "PDF":
                extracted_texts = ocr_service.extract_from_pdf(doc.file_path)
            else:
                res = ocr_service.extract_from_image(doc.file_path)
                extracted_texts = [res["text"]]

            await notification_service.send_ocr_progress(str(user_id), document_id, 60, "Parsing data")

            # Combine text and parse
            full_text = "\n".join(extracted_texts)
            parsed_data = ocr_service.parse_document(full_text, doc.document_category)
            
            # Save OCR result
            from app.models.ocr_result import OCRResult
            from sqlalchemy import func
            
            ocr_res = OCRResult(
                document_id=doc.id,
                raw_text=full_text,
                parsed_data=parsed_data,
                confidence_score=0.95,  # Mock calculation
                ocr_engine_version="Tesseract 5.x",
            )
            db.add(ocr_res)
            
            # Update doc status
            await document_repo.update(
                db, 
                db_obj=doc, 
                obj_in={"status": "OCR_COMPLETE", "processed_at": func.now()}
            )
            
            # Audit log
            await AuditLogger.log(
                db, 
                action=AuditLogger.COMPLETE_OCR,
                user_id=user_id,
                resource_type="document",
                resource_id=document_id,
            )

            await notification_service.send_ocr_progress(str(user_id), document_id, 100, "Complete")
            
        except Exception as e:
            log.error("ocr_processing_failed", doc_id=document_id, error=str(e))
            if doc:
                await document_repo.update(db, db_obj=doc, obj_in={"status": "OCR_FAILED"})
                await AuditLogger.log(
                    db, 
                    action=AuditLogger.FAIL_OCR,
                    user_id=user_id,
                    resource_type="document",
                    resource_id=document_id,
                    is_success=False,
                    error_detail=str(e),
                )
        finally:
            await db.commit()


@celery_app.task(bind=True, name="process_document_ocr")
def process_document_ocr(self, document_id: str, user_id: str) -> str:
    """Celery task wrapper to run the async OCR process."""
    loop = asyncio.get_event_loop()
    loop.run_until_complete(_process_ocr(document_id, user_id))
    return f"OCR task completed for doc {document_id}"
