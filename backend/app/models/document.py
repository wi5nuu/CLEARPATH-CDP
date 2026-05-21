"""CLEARPATH CDP — Document SQLAlchemy Model."""
import uuid
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Document(Base):
    """ORM model for uploaded customs documents (PDF/image)."""

    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    original_filename: Mapped[str] = mapped_column(String(500), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(500), nullable=False)
    file_path: Mapped[str] = mapped_column(String(1000), nullable=False)
    file_type: Mapped[str] = mapped_column(String(10), nullable=False)
    # file_type values: PDF, JPG, PNG, TIFF
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    document_category: Mapped[str] = mapped_column(String(20), nullable=False)
    # document_category values: BOL, PACKING_LIST, INVOICE, CIPL
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="UPLOADED", index=True)
    # Status values: UPLOADED, OCR_PROCESSING, OCR_COMPLETE, OCR_FAILED,
    #                READY_TO_SUBMIT, SUBMITTED, APPROVED, REJECTED
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="documents")  # type: ignore
    ocr_result: Mapped["OCRResult | None"] = relationship(  # type: ignore
        "OCRResult", back_populates="document", uselist=False, cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Document id={self.id} category={self.document_category} status={self.status}>"
