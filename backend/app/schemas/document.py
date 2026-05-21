"""CLEARPATH CDP — Document schemas."""
import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class DocumentBase(BaseModel):
    original_filename: str
    document_category: Literal["BOL", "PACKING_LIST", "INVOICE", "CIPL"]


class DocumentUpload(DocumentBase):
    pass


class DocumentStatus(BaseModel):
    status: str
    progress: int = 0
    stage: str | None = None


class DocumentResponse(DocumentBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    file_type: str
    file_size_bytes: int
    status: str
    uploaded_at: datetime
    processed_at: datetime | None
