"""CLEARPATH CDP — Customs Declaration SQLAlchemy Model."""
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CustomsDeclaration(Base):
    """ORM model for CEISA Customs Declarations (PIB/PEB)."""

    __tablename__ = "customs_declarations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )
    nomor_aju: Mapped[str | None] = mapped_column(String(50), unique=True, nullable=True)
    kode_dokumen: Mapped[str] = mapped_column(String(5), nullable=False, default="20")
    # 20 = PIB, 30 = PEB

    # Related source documents
    bol_document_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True
    )
    packing_list_document_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True
    )
    invoice_document_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True
    )

    # CEISA Payload & Status
    ceisa_payload: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, server_default='{}'
    )
    ceisa_payload_validated: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="DRAFT", index=True)
    # Status: DRAFT, VALIDATING, VALIDATED, SUBMITTING, SUBMITTED,
    #         APPROVED_GREEN, APPROVED_YELLOW, APPROVED_RED, REJECTED, ERROR

    # Response fields from CEISA
    kode_jalur: Mapped[str | None] = mapped_column(String(1), nullable=True)  # H, K, M
    nomor_daftar: Mapped[str | None] = mapped_column(String(100), nullable=True)
    nomor_sppb: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Timestamps
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_response_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="declarations")  # type: ignore
    responses: Mapped[list["CEISAResponse"]] = relationship(  # type: ignore
        "CEISAResponse", back_populates="declaration", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<CustomsDeclaration id={self.id} nomor_aju={self.nomor_aju} status={self.status}>"
