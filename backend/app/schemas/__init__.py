"""Schemas initialization and registry."""
from app.schemas.auth import LoginRequest, RefreshRequest, TokenResponse
from app.schemas.ceisa import CEISADeclarationHeader, CEISADetailBarang, CEISAPayload
from app.schemas.document import DocumentResponse, DocumentStatus, DocumentUpload
from app.schemas.notification import NotificationCreate, NotificationResponse
from app.schemas.ocr import (
    BillOfLadingData,
    InvoiceData,
    InvoiceItem,
    OCRResultResponse,
    PackingListData,
    PackingListItem,
)
from app.schemas.user import UserCreate, UserResponse, UserUpdate

__all__ = [
    "LoginRequest",
    "RefreshRequest",
    "TokenResponse",
    "UserCreate",
    "UserResponse",
    "UserUpdate",
    "DocumentUpload",
    "DocumentStatus",
    "DocumentResponse",
    "BillOfLadingData",
    "PackingListData",
    "PackingListItem",
    "InvoiceData",
    "InvoiceItem",
    "OCRResultResponse",
    "CEISADeclarationHeader",
    "CEISADetailBarang",
    "CEISAPayload",
    "NotificationCreate",
    "NotificationResponse",
]
