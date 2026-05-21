"""CLEARPATH CDP — Documents Router."""
import os
import shutil
import uuid

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.api.dependencies import CurrentUser, DbSession
from app.core.config import settings
from app.core.logger import AuditLogger
from app.repositories.document_repository import document_repo
from app.schemas.document import DocumentResponse, DocumentUpload
from app.utils.file_validator import FileValidator
from app.utils.helpers import generate_secure_filename

router = APIRouter()


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    db: DbSession,
    current_user: CurrentUser,
    file: UploadFile = File(...),
    document_category: str = Form(...),
) -> DocumentResponse:
    """Upload a customs document."""
    if document_category not in ["BOL", "PACKING_LIST", "INVOICE", "CIPL"]:
        raise HTTPException(status_code=400, detail="Invalid document category")

    # Read size
    await file.seek(0, 2)
    file_size = await file.tell()
    await file.seek(0)
    
    if file_size > settings.max_upload_size_bytes:
        raise HTTPException(status_code=413, detail="File too large")

    # Validate type and magic bytes
    try:
        await FileValidator.validate(file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Save file
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    secure_filename = generate_secure_filename(file.filename or "upload.tmp")
    file_path = os.path.join(settings.UPLOAD_DIR, secure_filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Save to DB
    doc_in = DocumentUpload(
        original_filename=file.filename or "unknown",
        document_category=document_category,
    )
    
    doc = await document_repo.create_with_user(
        db,
        obj_in=doc_in,
        user_id=current_user.id,
        file_path=file_path,
        file_type="PDF" if file.content_type == "application/pdf" else "IMAGE",
        file_size=file_size,
        stored_filename=secure_filename,
    )

    await AuditLogger.log(
        db, 
        action=AuditLogger.UPLOAD_DOCUMENT, 
        user_id=str(current_user.id),
        resource_type="document",
        resource_id=str(doc.id)
    )

    return doc


@router.get("", response_model=list[DocumentResponse])
async def list_documents(
    db: DbSession,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
) -> list[DocumentResponse]:
    """List all documents for the current user."""
    return await document_repo.get_multi_by_user(db, user_id=current_user.id, skip=skip, limit=limit)


@router.get("/{id}", response_model=DocumentResponse)
async def get_document(
    id: uuid.UUID,
    db: DbSession,
    current_user: CurrentUser,
) -> DocumentResponse:
    """Get document details."""
    doc = await document_repo.get(db, id=id)
    if not doc or doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.delete("/{id}")
async def delete_document(
    id: uuid.UUID,
    db: DbSession,
    current_user: CurrentUser,
) -> dict:
    """Delete a document."""
    doc = await document_repo.get(db, id=id)
    if not doc or doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Document not found")
        
    # Optional: Delete actual file
    try:
        if os.path.exists(doc.file_path):
            os.remove(doc.file_path)
    except Exception:
        pass
        
    await document_repo.remove(db, id=id)
    
    await AuditLogger.log(
        db, 
        action=AuditLogger.DELETE_DOCUMENT, 
        user_id=str(current_user.id),
        resource_type="document",
        resource_id=str(id)
    )
    
    return {"message": "Document deleted"}


@router.get("/{id}/download")
async def download_document(
    id: uuid.UUID,
    db: DbSession,
    current_user: CurrentUser,
):
    """Download original document file."""
    doc = await document_repo.get(db, id=id)
    if not doc or doc.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Document not found")
        
    if not os.path.exists(doc.file_path):
        raise HTTPException(status_code=404, detail="File not found on disk")
        
    return FileResponse(
        path=doc.file_path,
        filename=doc.original_filename,
        media_type="application/octet-stream"
    )
