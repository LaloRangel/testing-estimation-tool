"""
Authentication Endpoints
Handles user login, logout, and current user information
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from app.database import get_db
from app.schemas.user import UserLogin, Token, UserResponse
from app.models.user import User
from app.models.audit import AuditLog, ActionType, EntityType
from app.utils.security import (
    authenticate_user,
    create_access_token,
    get_current_active_user,
    update_last_login
)
from config import settings

router = APIRouter()


@router.post("/login", response_model=Token, summary="User Login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Authenticate user and return JWT token
    
    - **username**: Username for login
    - **password**: User password
    
    Returns:
    - **access_token**: JWT token for authentication
    - **token_type**: Token type (bearer)
    - **expires_in**: Token expiration time in seconds
    - **user**: Authenticated user information
    """
    # Authenticate user
    user = authenticate_user(db, form_data.username, form_data.password)
    
    if not user:
        # Log failed login attempt
        audit_log = AuditLog(
            user_id=None,  # Unknown user
            action_type=ActionType.LOGIN,
            entity_type=EntityType.USER,
            details={"username": form_data.username, "success": False}
        )
        db.add(audit_log)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login
    update_last_login(db, user)
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.user_id, "username": user.username},
        expires_delta=access_token_expires
    )
    
    # Log successful login
    audit_log = AuditLog(
        user_id=user.user_id,
        action_type=ActionType.LOGIN,
        entity_type=EntityType.USER,
        details={"username": user.username, "success": True}
    )
    db.add(audit_log)
    db.commit()
    
    # Return token and user info
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60,  # Convert to seconds
        user=UserResponse.from_orm(user)
    )


@router.post("/logout", summary="User Logout")
async def logout(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Logout current user
    
    Note: Since we're using JWT tokens, actual logout is handled client-side
    by removing the token. This endpoint is for logging the logout event.
    
    Returns:
    - Success message
    """
    # Log logout event
    audit_log = AuditLog(
        user_id=current_user.user_id,
        action_type=ActionType.LOGOUT,
        entity_type=EntityType.USER,
        details={"username": current_user.username}
    )
    db.add(audit_log)
    db.commit()
    
    return {
        "success": True,
        "message": "Successfully logged out"
    }


@router.get("/me", response_model=UserResponse, summary="Get Current User")
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current authenticated user information
    
    Returns:
    - Current user details
    """
    return UserResponse.from_orm(current_user)


@router.post("/refresh", response_model=Token, summary="Refresh Token")
async def refresh_token(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Refresh JWT token for current user
    
    Returns:
    - New access token with extended expiration
    """
    # Create new access token
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": current_user.user_id, "username": current_user.username},
        expires_delta=access_token_expires
    )
    
    # Update last login
    update_last_login(db, current_user)
    
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60,
        user=UserResponse.from_orm(current_user)
    )

# Made with Bob
