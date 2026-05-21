"""CLEARPATH CDP — Auth Router."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.dependencies import CurrentUser, DbSession, TokenDep
from app.core.logger import AuditLogger
from app.core.security import JWTManager, PasswordHasher
from app.repositories.user_repository import user_repo
from app.schemas.auth import RefreshRequest, TokenResponse
from app.schemas.user import UserResponse

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(
    db: DbSession,
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
) -> TokenResponse:
    """Authenticate user and issue access + refresh tokens."""
    user = await user_repo.get_by_email(db, email=form_data.username)
    
    if not user or not PasswordHasher.verify(form_data.password, user.hashed_password):
        if user:
            await AuditLogger.log(
                db, action=AuditLogger.LOGIN_FAILED, user_id=str(user.id), is_success=False
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    if not user.is_active:
        await AuditLogger.log(
            db, action=AuditLogger.LOGIN_FAILED, user_id=str(user.id), is_success=False, error_detail="Inactive user"
        )
        raise HTTPException(status_code=400, detail="Inactive user")

    # Update last login
    user.last_login = datetime.now(timezone.utc)
    await db.commit()

    # Create tokens
    access_token = JWTManager.create_access_token(str(user.id), extra_claims={"role": user.role})
    refresh_token, jti = JWTManager.create_refresh_token(str(user.id))
    
    # Store refresh jti
    await JWTManager.store_refresh_token(str(user.id), jti)

    # Set httpOnly cookie for refresh token
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="strict",
        max_age=7 * 24 * 60 * 60,
    )
    
    await AuditLogger.log(db, action=AuditLogger.LOGIN_SUCCESS, user_id=str(user.id))

    return TokenResponse(
        access_token=access_token,
        expires_in=15 * 60,  # 15 minutes
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    db: DbSession,
    request: RefreshRequest,  # Could also come from cookie
) -> TokenResponse:
    """Issue a new access token using a valid refresh token."""
    try:
        payload = JWTManager.decode_token(request.refresh_token)
        user_id = payload.get("sub")
        jti = payload.get("jti")
        token_type = payload.get("type")
        
        if token_type != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
            
        stored_jti = await JWTManager.get_stored_refresh_jti(user_id)
        if not stored_jti or stored_jti != jti:
            raise HTTPException(status_code=401, detail="Refresh token reused or revoked")
            
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    user = await user_repo.get(db, id=user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")

    # Rotate refresh token (revoke old, create new)
    new_access_token = JWTManager.create_access_token(str(user.id), extra_claims={"role": user.role})
    
    return TokenResponse(
        access_token=new_access_token,
        expires_in=15 * 60,
    )


@router.post("/logout")
async def logout(
    db: DbSession,
    current_user: CurrentUser,
    token: TokenDep,
    response: Response,
) -> dict:
    """Logout user, blacklist access token and revoke refresh token."""
    # Blacklist current access token
    try:
        payload = JWTManager.decode_token(token)
        jti = payload.get("jti")
        exp = payload.get("exp")
        now = datetime.now(timezone.utc).timestamp()
        ttl = int(exp - now)
        if ttl > 0:
            await JWTManager.blacklist_token(jti, ttl)
    except Exception:
        pass
        
    # Revoke refresh token
    await JWTManager.revoke_refresh_token(str(current_user.id))
    
    # Clear cookie
    response.delete_cookie(key="refresh_token")
    
    await AuditLogger.log(db, action=AuditLogger.LOGOUT, user_id=str(current_user.id))
    
    return {"message": "Successfully logged out"}


@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: CurrentUser) -> UserResponse:
    """Get current user info."""
    return current_user
