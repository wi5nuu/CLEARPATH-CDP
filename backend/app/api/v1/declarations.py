"""CLEARPATH CDP — Declarations Router."""
import uuid

from fastapi import APIRouter, HTTPException

from app.api.dependencies import CurrentUser, DbSession
from app.core.logger import AuditLogger
from app.repositories.declaration_repository import declaration_repo
from app.repositories.document_repository import document_repo
from app.schemas.ceisa import CEISAPayload
from app.services.declaration_builder import DeclarationBuilder

router = APIRouter()


@router.post("/build")
async def build_declaration(
    bol_id: uuid.UUID,
    pl_id: uuid.UUID,
    inv_id: uuid.UUID,
    db: DbSession,
    current_user: CurrentUser,
    kode_dokumen: str = "20",
) -> dict:
    """Build a CEISA Declaration payload from 3 OCR-processed documents."""
    # Verify documents exist and belong to user
    bol = await document_repo.get_with_ocr(db, id=bol_id)
    pl = await document_repo.get_with_ocr(db, id=pl_id)
    inv = await document_repo.get_with_ocr(db, id=inv_id)
    
    docs = [bol, pl, inv]
    if any(d is None or d.user_id != current_user.id for d in docs):
        raise HTTPException(status_code=404, detail="One or more documents not found")
        
    if any(d.status != "OCR_COMPLETE" for d in docs):
        raise HTTPException(status_code=400, detail="All documents must be OCR_COMPLETE")

    builder = DeclarationBuilder()
    declaration = await builder.build_from_documents(
        db=db,
        user_id=current_user.id,
        bol_doc=bol,
        pl_doc=pl,
        inv_doc=inv,
        kode_dokumen=kode_dokumen,
    )

    return {"message": "Declaration built successfully", "declaration_id": declaration.id}


@router.get("", response_model=list[dict])
async def list_declarations(
    db: DbSession,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
) -> list[dict]:
    """List all declarations for the current user."""
    decls = await declaration_repo.get_multi_by_user(db, user_id=current_user.id, skip=skip, limit=limit)
    # Basic serialization for demo
    return [
        {
            "id": str(d.id),
            "nomor_aju": d.nomor_aju,
            "kode_dokumen": d.kode_dokumen,
            "status": d.status,
            "created_at": d.created_at,
        }
        for d in decls
    ]


@router.get("/{id}")
async def get_declaration(
    id: uuid.UUID,
    db: DbSession,
    current_user: CurrentUser,
) -> dict:
    """Get full declaration details including CEISA responses."""
    decl = await declaration_repo.get_with_responses(db, id=id)
    if not decl or decl.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Declaration not found")
        
    return {
        "id": str(decl.id),
        "nomor_aju": decl.nomor_aju,
        "status": decl.status,
        "ceisa_payload": decl.ceisa_payload,
        "responses": [
            {
                "kode_respon": r.kode_respon,
                "status_http": r.status_http,
                "is_final": r.is_final,
                "received_at": r.received_at,
                "body": r.response_body,
            }
            for r in decl.responses
        ]
    }


@router.put("/{id}/payload")
async def update_payload(
    id: uuid.UUID,
    payload: CEISAPayload,
    db: DbSession,
    current_user: CurrentUser,
) -> dict:
    """Manually update the CEISA JSON payload before submission."""
    decl = await declaration_repo.get(db, id=id)
    if not decl or decl.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Declaration not found")
        
    if decl.status not in ["DRAFT", "VALIDATING", "ERROR"]:
        raise HTTPException(status_code=400, detail="Cannot edit submitted declaration")

    await declaration_repo.update(db, db_obj=decl, obj_in={"ceisa_payload": payload.model_dump()})
    return {"message": "Payload updated successfully"}


@router.post("/{id}/submit")
async def submit_declaration(
    id: uuid.UUID,
    db: DbSession,
    current_user: CurrentUser,
) -> dict:
    """Submit declaration to CEISA via Celery task."""
    decl = await declaration_repo.get(db, id=id)
    if not decl or decl.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Declaration not found")
        
    if decl.status not in ["DRAFT", "VALIDATING", "ERROR"]:
        raise HTTPException(status_code=400, detail="Declaration already submitted")

    # Enqueue task
    from app.tasks.ceisa_tasks import submit_declaration_to_ceisa
    task = submit_declaration_to_ceisa.delay(str(id), str(current_user.id))
    
    await AuditLogger.log(
        db, 
        action=AuditLogger.SUBMIT_DECLARATION, 
        user_id=str(current_user.id),
        resource_type="declaration",
        resource_id=str(id)
    )

    return {"message": "Submission started", "task_id": task.id}
