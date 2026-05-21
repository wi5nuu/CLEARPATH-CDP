"""CLEARPATH CDP — Notifications Router."""
import uuid

from fastapi import APIRouter

from app.api.dependencies import CurrentUser, DbSession
from app.models.notification import Notification

router = APIRouter()


@router.get("")
async def list_notifications(
    db: DbSession,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 50,
):
    """List notifications for the current user."""
    # Standard SQLAlchemy query, skipping full repo pattern for brevity in demo
    from sqlalchemy import select
    result = await db.execute(
        select(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.patch("/{id}/read")
async def mark_notification_read(
    id: uuid.UUID,
    db: DbSession,
    current_user: CurrentUser,
):
    """Mark a notification as read."""
    from sqlalchemy import select
    result = await db.execute(select(Notification).filter(Notification.id == id, Notification.user_id == current_user.id))
    notif = result.scalars().first()
    
    if notif:
        notif.is_read = True
        await db.commit()
        return {"message": "Notification marked as read"}
    return {"message": "Notification not found"}, 404
