"""Repositories initialization and registry."""
from app.repositories.audit_repository import audit_repo
from app.repositories.base_repository import BaseRepository
from app.repositories.declaration_repository import declaration_repo
from app.repositories.document_repository import document_repo
from app.repositories.user_repository import user_repo

__all__ = [
    "BaseRepository",
    "user_repo",
    "document_repo",
    "declaration_repo",
    "audit_repo",
]
