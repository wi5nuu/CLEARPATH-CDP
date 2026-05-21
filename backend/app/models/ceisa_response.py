"""CLEARPATH CDP — CEISA Response SQLAlchemy Model."""
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CEISAResponse(Base):
    """ORM model for tracking CEISA API responses."""

    __tablename__ = "ceisa_responses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    declaration_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("customs_declarations.id"), nullable=False
    )
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    kode_respon: Mapped[str | None] = mapped_column(String(10), nullable=True)
    status_http: Mapped[int | None] = mapped_column(Integer, nullable=True)
    response_body: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, server_default='{}'
    )
    is_final: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    # Relationships
    declaration: Mapped["CustomsDeclaration"] = relationship(  # type: ignore
        "CustomsDeclaration", back_populates="responses"
    )

    def __repr__(self) -> str:
        return f"<CEISAResponse id={self.id} attempt={self.attempt_number} kode_respon={self.kode_respon}>"
