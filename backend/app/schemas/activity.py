"""
Activity Schemas
Pydantic models for activity-related requests and responses
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.activity import ActivityActionType


class ActivityBase(BaseModel):
    """Base activity schema"""
    activity_name: str = Field(..., min_length=1, max_length=200, description="Name of the activity")
    description: Optional[str] = Field(None, description="Optional description of the activity")


class ActivityCreate(ActivityBase):
    """Schema for creating a new activity"""
    
    class Config:
        json_schema_extra = {
            "example": {
                "activity_name": "Test Planning",
                "description": "Initial test planning and strategy definition"
            }
        }


class ActivityUpdate(BaseModel):
    """Schema for updating an activity"""
    activity_name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    is_active: Optional[bool] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "activity_name": "Test Planning and Strategy",
                "description": "Updated description",
                "is_active": True
            }
        }


class ActivityResponse(ActivityBase):
    """Schema for activity response"""
    activity_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    updated_by: int
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "activity_id": 1,
                "activity_name": "Test Planning",
                "description": "Initial test planning and strategy definition",
                "is_active": True,
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-01-20T14:25:00Z",
                "updated_by": 1
            }
        }


class ActivityHistoryResponse(BaseModel):
    """Schema for activity history response"""
    history_id: int
    activity_id: int
    action_type: ActivityActionType
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    changed_by: int
    changed_at: datetime
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "history_id": 1,
                "activity_id": 1,
                "action_type": "updated",
                "old_value": '{"activity_name": "Test Planning"}',
                "new_value": '{"activity_name": "Test Planning and Strategy"}',
                "changed_by": 1,
                "changed_at": "2024-01-20T14:25:00Z"
            }
        }

# Made with Bob
