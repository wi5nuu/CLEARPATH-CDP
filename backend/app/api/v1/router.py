"""CLEARPATH CDP — V1 API Router."""
from fastapi import APIRouter

from app.api.v1 import (
    admin,
    auth,
    ceisa,
    declarations,
    documents,
    notifications,
    ocr,
    reports,
    users,
    websocket,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_router.include_router(ocr.router, prefix="/ocr", tags=["ocr"])
api_router.include_router(declarations.router, prefix="/declarations", tags=["declarations"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(ceisa.router, prefix="/sim/ceisa", tags=["ceisa_simulator"])
api_router.include_router(websocket.router, tags=["websocket"])
