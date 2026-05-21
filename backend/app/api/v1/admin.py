"""CLEARPATH CDP — Admin Router."""
from fastapi import APIRouter, HTTPException

from app.api.dependencies import DbSession, RequireAdmin
from app.repositories.audit_repository import audit_repo
from app.repositories.user_repository import user_repo
from app.schemas.user import UserCreate, UserResponse, UserUpdate

router = APIRouter()


@router.get("/users", response_model=list[UserResponse])
async def list_users(
    admin: RequireAdmin,
    db: DbSession,
    skip: int = 0,
    limit: int = 100,
):
    """List all users (Admin only)."""
    return await user_repo.get_multi(db, skip=skip, limit=limit)


@router.post("/users", response_model=UserResponse)
async def create_user(
    admin: RequireAdmin,
    db: DbSession,
    user_in: UserCreate,
):
    """Create a new user (Admin only)."""
    existing = await user_repo.get_by_email(db, email=user_in.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    return await user_repo.create(db, obj_in=user_in)


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    admin: RequireAdmin,
    db: DbSession,
    user_in: UserUpdate,
):
    """Update a user (Admin only)."""
    user = await user_repo.get(db, id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return await user_repo.update(db, db_obj=user, obj_in=user_in)


@router.get("/audit-logs")
async def list_audit_logs(
    admin: RequireAdmin,
    db: DbSession,
    skip: int = 0,
    limit: int = 100,
):
    """View system audit logs (Admin only)."""
    logs = await audit_repo.get_multi(db, skip=skip, limit=limit)
    return logs
