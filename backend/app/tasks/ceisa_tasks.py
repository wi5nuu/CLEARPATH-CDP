"""CLEARPATH CDP — Background CEISA Tasks."""
import asyncio
import uuid

import structlog

from app.core.database import DatabaseManager
from app.core.logger import AuditLogger
from app.repositories.declaration_repository import declaration_repo
from app.services.ceisa_client import CEISAClient
from app.services.notification_service import notification_service
from app.tasks.celery_app import celery_app

log = structlog.get_logger(__name__)


async def _submit_ceisa(declaration_id: str, user_id: str) -> None:
    """Async core logic for submitting to CEISA."""
    if DatabaseManager._engine is None:
        await DatabaseManager.init()

    factory = DatabaseManager.get_session_factory()
    async with factory() as db:
        try:
            decl_uuid = uuid.UUID(declaration_id)
            decl = await declaration_repo.get(db, id=decl_uuid)
            
            if not decl:
                log.error("ceisa_decl_not_found", decl_id=declaration_id)
                return

            await declaration_repo.update(db, db_obj=decl, obj_in={"status": "SUBMITTING"})

            client = CEISAClient()
            response = await client.submit_document(decl.ceisa_payload)
            
            status_code = response.get("status_code", 500)
            body = response.get("body", {})
            
            # Map simulator status codes to our internal status
            new_status = "ERROR"
            if status_code in (201, 202, 203):
                new_status = "SUBMITTED"
            elif status_code == 400:
                new_status = "REJECTED"
            elif status_code == 422:
                new_status = "REJECTED"

            # Save response
            from app.models.ceisa_response import CEISAResponse
            ceisa_resp = CEISAResponse(
                declaration_id=decl.id,
                kode_respon=body.get("kodeRespon"),
                status_http=status_code,
                response_body=body,
                is_final=True if status_code in (201, 422) else False,
            )
            db.add(ceisa_resp)
            
            update_data = {
                "status": new_status,
                "kode_jalur": body.get("kodeJalur"),
                "nomor_daftar": body.get("nomorDaftar"),
                "nomor_sppb": body.get("sppbNomor"),
            }
            # Adjust status based on jalur if SPPB issued immediately
            if body.get("kodeJalur") == "H" and body.get("sppbNomor"):
                update_data["status"] = "APPROVED_GREEN"

            await declaration_repo.update(db, db_obj=decl, obj_in=update_data)
            
            await AuditLogger.log(
                db, 
                action=AuditLogger.RECEIVE_CEISA_RESPONSE,
                user_id=user_id,
                resource_type="declaration",
                resource_id=declaration_id,
                response_status=status_code,
            )

        except Exception as e:
            log.error("ceisa_submit_failed", decl_id=declaration_id, error=str(e))
            if 'decl' in locals() and decl:
                await declaration_repo.update(db, db_obj=decl, obj_in={"status": "ERROR"})
        finally:
            await db.commit()


@celery_app.task(bind=True, name="submit_declaration_to_ceisa")
def submit_declaration_to_ceisa(self, declaration_id: str, user_id: str) -> str:
    """Celery task wrapper to run the async CEISA submit process."""
    loop = asyncio.get_event_loop()
    loop.run_until_complete(_submit_ceisa(declaration_id, user_id))
    return f"CEISA submit task completed for decl {declaration_id}"
