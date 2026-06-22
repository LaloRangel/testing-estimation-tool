"""
User Schemas
Pydantic models for user-related requests and responses
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from app.models.user import UserRole


class UserBase(BaseModel):
    """Base user schema with common fields"""
    username: str = Field(..., min_length=3, max_length=50, description="Username for login")
    full_name: str = Field(..., min_length=1, max_length=200, description="User's full name")
    email: EmailStr = Field(..., description="User's email address")
    role: UserRole = Field(default=UserRole.TESTER, description="User role")


class UserCreate(UserBase):
    """Schema for creating a new user"""
    password: str = Field(..., min_length=8, max_length=100, description="User password (min 8 characters)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john.doe",
                "full_name": "John Doe",
                "email": "john.doe@example.com",
                "role": "tester",
                "password": "SecurePass123!"
            }
        }


class UserUpdate(BaseModel):
    """Schema for updating user information"""
    full_name: Optional[str] = Field(None, min_length=1, max_length=200)
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None
    password: Optional[str] = Field(None, min_length=8, max_length=100)
    
    class Config:
        json_schema_extra = {
            "example": {
                "full_name": "John Updated Doe",
                "email": "john.updated@example.com"
            }
        }


class UserResponse(UserBase):
    """Schema for user response (excludes password)"""
    user_id: int
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "user_id": 1,
                "username": "john.doe",
                "full_name": "John Doe",
                "email": "john.doe@example.com",
                "role": "tester",
                "is_active": True,
                "created_at": "2024-01-15T10:30:00Z",
                "last_login": "2024-01-20T14:25:00Z"
            }
        }


class UserLogin(BaseModel):
    """Schema for user login"""
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john.doe",
                "password": "SecurePass123!"
            }
        }


class Token(BaseModel):
    """Schema for JWT token response"""
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")
    user: UserResponse = Field(..., description="Authenticated user information")
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 36000,
                "user": {
                    "user_id": 1,
                    "username": "john.doe",
                    "full_name": "John Doe",
                    "email": "john.doe@example.com",
                    "role": "tester",
                    "is_active": True,
                    "created_at": "2024-01-15T10:30:00Z",
                    "last_login": "2024-01-20T14:25:00Z"
                }
            }
        }


class TokenData(BaseModel):
    """Schema for token payload data"""
    user_id: Optional[int] = None
    username: Optional[str] = None

# Made with Bob
