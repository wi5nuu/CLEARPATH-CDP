"""CLEARPATH CDP — OCR Result SQLAlchemy Model."""
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import DECIMAL, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class OCRResult(Base):
    """ORM model for OCR parsing results and extracted data."""

    __tablename__ = "ocr_results"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False
    )
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    parsed_data: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, server_default='{}'
    )
    confidence_score: Mapped[float | None] = mapped_column(
        DECIMAL(5, 4), nullable=True
    )
    ocr_engine_version: Mapped[str | None] = mapped_column(String(50), nullable=True)
    processing_time_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    # Relationships
    document: Mapped["Document"] = relationship("Document", back_populates="ocr_result")  # type: ignore

    def __repr__(self) -> str:
        return f"<OCRResult id={self.id} document_id={self.document_id}>"
