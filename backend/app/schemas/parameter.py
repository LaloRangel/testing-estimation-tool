"""
Parameter Schemas
Pydantic models for parameter-related requests and responses
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal
from app.models.parameter import ParameterType, ComplexityLevel


class ParameterBase(BaseModel):
    """Base parameter schema"""
    parameter_type: ParameterType = Field(..., description="Type of parameter (analysis, design, execution, data)")
    complexity_level: ComplexityLevel = Field(..., description="Complexity level (low, medium, high, very_high)")
    effort_hours: Decimal = Field(..., ge=0, description="Effort hours (must be >= 0)")


class ParameterCreate(ParameterBase):
    """Schema for creating a new parameter"""
    
    class Config:
        json_schema_extra = {
            "example": {
                "parameter_type": "design",
                "complexity_level": "medium",
                "effort_hours": 2.0
            }
        }


class ParameterUpdate(BaseModel):
    """Schema for updating a parameter"""
    effort_hours: Decimal = Field(..., ge=0, description="New effort hours value")
    change_reason: Optional[str] = Field(None, max_length=500, description="Reason for the change")
    
    class Config:
        json_schema_extra = {
            "example": {
                "effort_hours": 2.5,
                "change_reason": "Calibration based on actual project data"
            }
        }


class ParameterResponse(ParameterBase):
    """Schema for parameter response"""
    parameter_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    updated_by: int
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "parameter_id": 1,
                "parameter_type": "design",
                "complexity_level": "medium",
                "effort_hours": 2.0,
                "is_active": True,
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-01-20T14:25:00Z",
                "updated_by": 1
            }
        }


class ParameterHistoryResponse(BaseModel):
    """Schema for parameter history response"""
    history_id: int
    parameter_id: int
    parameter_type: ParameterType
    complexity_level: ComplexityLevel
    old_value: Decimal
    new_value: Decimal
    changed_by: int
    changed_at: datetime
    change_reason: Optional[str] = None
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "history_id": 1,
                "parameter_id": 1,
                "parameter_type": "design",
                "complexity_level": "medium",
                "old_value": 2.0,
                "new_value": 2.5,
                "changed_by": 1,
                "changed_at": "2024-01-20T14:25:00Z",
                "change_reason": "Calibration based on actual project data"
            }
        }


class ParameterBulkUpdate(BaseModel):
    """Schema for bulk parameter updates"""
    parameters: list[ParameterUpdate] = Field(..., description="List of parameters to update")
    change_reason: Optional[str] = Field(None, description="Common reason for all changes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "parameters": [
                    {"parameter_id": 1, "effort_hours": 1.5},
                    {"parameter_id": 2, "effort_hours": 3.0}
                ],
                "change_reason": "Annual calibration"
            }
        }

# Made with Bob
