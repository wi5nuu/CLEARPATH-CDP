"""CLEARPATH CDP — Document Repository."""
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.document import Document
from app.models.ocr_result import OCRResult
from app.repositories.base_repository import BaseRepository
from app.schemas.document import DocumentUpload


class DocumentRepository(BaseRepository[Document, DocumentUpload, DocumentUpload]):
    """Document repository with user filtering and OCR eager loading."""

    async def get_multi_by_user(
        self, db: AsyncSession, *, user_id: uuid.UUID, skip: int = 0, limit: int = 100
    ) -> list[Document]:
        """Get documents belonging to a specific user."""
        result = await db.execute(
            select(Document)
            .filter(Document.user_id == user_id)
            .order_by(Document.uploaded_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_with_ocr(self, db: AsyncSession, *, id: uuid.UUID) -> Document | None:
        """Get a document and eagerly load its OCR result."""
        result = await db.execute(
            select(Document)
            .options(selectinload(Document.ocr_result))
            .filter(Document.id == id)
        )
        return result.scalars().first()

    async def create_with_user(
        self, db: AsyncSession, *, obj_in: DocumentUpload, user_id: uuid.UUID, file_path: str, file_type: str, file_size: int, stored_filename: str
    ) -> Document:
        """Create a document record linked to a user."""
        db_obj = Document(
            user_id=user_id,
            original_filename=obj_in.original_filename,
            stored_filename=stored_filename,
            file_path=file_path,
            file_type=file_type,
            file_size_bytes=file_size,
            document_category=obj_in.document_category,
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj


document_repo = DocumentRepository(Document)
