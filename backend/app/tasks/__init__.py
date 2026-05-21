"""Tasks initialization and registry."""
from app.tasks.celery_app import celery_app
from app.tasks.ceisa_tasks import submit_declaration_to_ceisa
from app.tasks.ocr_tasks import process_document_ocr

__all__ = [
    "celery_app",
    "submit_declaration_to_ceisa",
    "process_document_ocr",
]
