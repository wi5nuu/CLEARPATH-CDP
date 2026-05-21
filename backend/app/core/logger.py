"""CLEARPATH CDP — Structured logging with Structlog + Audit trail."""
import sys
import uuid
from datetime import datetime, timezone
from typing import Any

import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings


def configure_logging() -> None:
    """Configure structlog for structured JSON output in production, pretty in dev."""
    shared_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
    ]

    if settings.APP_ENV == "production":
        processors = shared_processors + [structlog.processors.JSONRenderer()]
        renderer = structlog.processors.JSONRenderer()
    else:
        processors = shared_processors + [
            structlog.dev.ConsoleRenderer(colors=True),
        ]
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    structlog.configure(
        processors=shared_processors + [renderer],
        wrapper_class=structlog.make_filtering_bound_logger(20),  # INFO level
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(sys.stdout),
        cache_logger_on_first_use=True,
    )


# Initialize logging on import
configure_logging()


class AuditLogger:
    """
    Records security-sensitive actions to the audit_logs table.
    Provides a structured interface for all auditable events.
    """

    # Predefined action constants
    LOGIN_SUCCESS = "LOGIN_SUCCESS"
    LOGIN_FAILED = "LOGIN_FAILED"
    LOGOUT = "LOGOUT"
    UPLOAD_DOCUMENT = "UPLOAD_DOCUMENT"
    DELETE_DOCUMENT = "DELETE_DOCUMENT"
    START_OCR = "START_OCR"
    COMPLETE_OCR = "COMPLETE_OCR"
    FAIL_OCR = "FAIL_OCR"
    SUBMIT_DECLARATION = "SUBMIT_DECLARATION"
    RECEIVE_CEISA_RESPONSE = "RECEIVE_CEISA_RESPONSE"
    EXPORT_REPORT = "EXPORT_REPORT"
    CREATE_USER = "CREATE_USER"
    UPDATE_USER = "UPDATE_USER"
    DEACTIVATE_USER = "DEACTIVATE_USER"
    RESET_PASSWORD = "RESET_PASSWORD"

    @staticmethod
    async def log(
        db: AsyncSession,
        action: str,
        user_id: str | None = None,
        resource_type: str | None = None,
        resource_id: str | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        request_metadata: dict[str, Any] | None = None,
        response_status: int | None = None,
        is_success: bool = True,
        error_detail: str | None = None,
    ) -> None:
        """
        Write an audit log entry to the database.

        Args:
            db: Async database session.
            action: Action constant string (e.g., LOGIN_SUCCESS).
            user_id: UUID of the acting user.
            resource_type: Type of resource affected (e.g., 'document').
            resource_id: UUID of the affected resource.
            ip_address: Client IP address.
            user_agent: Client User-Agent header.
            request_metadata: Additional structured metadata.
            response_status: HTTP response status code.
            is_success: Whether the action succeeded.
            error_detail: Error message if action failed.
        """
        from app.models.audit_log import AuditLog

        entry = AuditLog(
            id=str(uuid.uuid4()),
            user_id=user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            user_agent=user_agent,
            request_metadata=request_metadata or {},
            response_status=response_status,
            is_success=is_success,
            error_detail=error_detail,
            created_at=datetime.now(timezone.utc),
        )
        db.add(entry)
        structlog.get_logger().info(
            "audit_event",
            action=action,
            user_id=user_id,
            resource_type=resource_type,
            resource_id=str(resource_id) if resource_id else None,
            is_success=is_success,
        )
