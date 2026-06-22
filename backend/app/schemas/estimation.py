"""
Estimation Schemas
Pydantic models for estimation-related requests and responses
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal
from app.models.estimation import EstimationStatus


# Functionality Schemas
class FunctionalityBase(BaseModel):
    """Base functionality schema"""
    functionality_name: str = Field(..., min_length=1, max_length=200, description="Name of the functionality")
    tc_low_complexity: int = Field(default=0, ge=0, description="Number of low complexity test cases")
    tc_medium_complexity: int = Field(default=0, ge=0, description="Number of medium complexity test cases")
    tc_high_complexity: int = Field(default=0, ge=0, description="Number of high complexity test cases")
    tc_very_high_complexity: int = Field(default=0, ge=0, description="Number of very high complexity test cases")


class FunctionalityCreate(FunctionalityBase):
    """Schema for creating a functionality"""
    
    class Config:
        json_schema_extra = {
            "example": {
                "functionality_name": "Login Module",
                "tc_low_complexity": 10,
                "tc_medium_complexity": 5,
                "tc_high_complexity": 3,
                "tc_very_high_complexity": 1
            }
        }


class FunctionalityResponse(FunctionalityBase):
    """Schema for functionality response with calculated values"""
    functionality_id: int
    total_test_cases: int
    design_hours_low: Decimal
    design_hours_medium: Decimal
    design_hours_high: Decimal
    design_hours_very_high: Decimal
    execution_hours_low: Decimal
    execution_hours_medium: Decimal
    execution_hours_high: Decimal
    execution_hours_very_high: Decimal
    data_hours_low: Decimal
    data_hours_medium: Decimal
    data_hours_high: Decimal
    data_hours_very_high: Decimal
    
    class Config:
        from_attributes = True


# Estimation Activity Schemas
class EstimationActivityBase(BaseModel):
    """Base estimation activity schema"""
    activity_id: int = Field(..., description="ID of the activity from catalog")
    estimated_minutes: int = Field(..., ge=0, description="Estimated minutes for this activity")


class EstimationActivityCreate(EstimationActivityBase):
    """Schema for creating an estimation activity"""
    
    class Config:
        json_schema_extra = {
            "example": {
                "activity_id": 1,
                "estimated_minutes": 120
            }
        }


class EstimationActivityResponse(EstimationActivityBase):
    """Schema for estimation activity response"""
    estimation_activity_id: int
    activity_name: str
    estimated_hours: Decimal
    
    class Config:
        from_attributes = True


# Main Estimation Schemas
class EstimationBase(BaseModel):
    """Base estimation schema"""
    client_name: str = Field(..., min_length=1, max_length=200, description="Client name")
    project_name: str = Field(..., min_length=1, max_length=200, description="Project name")
    project_description: Optional[str] = Field(None, description="Optional project description")
    estimated_start_date: Optional[date] = Field(None, description="Estimated project start date")
    estimated_end_date: Optional[date] = Field(None, description="Estimated project end date")
    regression_percentage: Decimal = Field(default=0, ge=0, le=100, description="Regression percentage (0-100)")
    retest_percentage: Decimal = Field(default=0, ge=0, le=100, description="Retest percentage (0-100)")
    uat_support_percentage: Optional[Decimal] = Field(default=0, ge=0, le=100, description="UAT support percentage")


class EstimationCreate(EstimationBase):
    """Schema for creating a new estimation"""
    functionalities: List[FunctionalityCreate] = Field(..., min_items=1, description="List of functionalities (at least 1 required)")
    activities: Optional[List[EstimationActivityCreate]] = Field(default=[], description="List of additional activities")
    
    class Config:
        json_schema_extra = {
            "example": {
                "client_name": "ABC Corporation",
                "project_name": "Portal Upgrade",
                "project_description": "Upgrade existing customer portal",
                "estimated_start_date": "2024-02-01",
                "estimated_end_date": "2024-04-30",
                "regression_percentage": 25.0,
                "retest_percentage": 15.0,
                "uat_support_percentage": 10.0,
                "functionalities": [
                    {
                        "functionality_name": "Login Module",
                        "tc_low_complexity": 10,
                        "tc_medium_complexity": 5,
                        "tc_high_complexity": 3,
                        "tc_very_high_complexity": 1
                    },
                    {
                        "functionality_name": "Dashboard",
                        "tc_low_complexity": 15,
                        "tc_medium_complexity": 8,
                        "tc_high_complexity": 2,
                        "tc_very_high_complexity": 0
                    }
                ],
                "activities": [
                    {
                        "activity_id": 1,
                        "estimated_minutes": 120
                    },
                    {
                        "activity_id": 2,
                        "estimated_minutes": 180
                    }
                ]
            }
        }


class EstimationUpdate(BaseModel):
    """Schema for updating an estimation"""
    client_name: Optional[str] = Field(None, min_length=1, max_length=200)
    project_name: Optional[str] = Field(None, min_length=1, max_length=200)
    project_description: Optional[str] = None
    estimated_start_date: Optional[date] = None
    estimated_end_date: Optional[date] = None
    regression_percentage: Optional[Decimal] = Field(None, ge=0, le=100)
    retest_percentage: Optional[Decimal] = Field(None, ge=0, le=100)
    uat_support_percentage: Optional[Decimal] = Field(None, ge=0, le=100)
    functionalities: Optional[List[FunctionalityCreate]] = None
    activities: Optional[List[EstimationActivityCreate]] = None
    status: Optional[EstimationStatus] = None


class EstimationResponse(EstimationBase):
    """Schema for estimation response with all calculated values"""
    estimation_id: int
    folio: str
    total_test_cases: int
    regression_test_cases: Decimal
    retest_test_cases: Decimal
    total_design_hours: Decimal
    total_execution_hours: Decimal
    total_data_hours: Decimal
    total_regression_hours: Decimal
    total_retest_hours: Decimal
    total_activities_hours: Decimal
    total_hours: Decimal
    weighted_avg_execution: Decimal
    status: EstimationStatus
    created_by: int
    created_at: datetime
    updated_by: Optional[int] = None
    updated_at: datetime
    functionalities: List[FunctionalityResponse] = []
    activities: List[EstimationActivityResponse] = []
    
    class Config:
        from_attributes = True


class EstimationSummary(BaseModel):
    """Schema for estimation summary (list view)"""
    estimation_id: int
    folio: str
    client_name: str
    project_name: str
    total_test_cases: int
    total_hours: Decimal
    status: EstimationStatus
    created_by: int
    created_at: datetime
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "estimation_id": 1,
                "folio": "EST-2024-001",
                "client_name": "ABC Corporation",
                "project_name": "Portal Upgrade",
                "total_test_cases": 44,
                "total_hours": 159.0,
                "status": "active",
                "created_by": 1,
                "created_at": "2024-01-15T10:30:00Z"
            }
        }


class EstimationSearchParams(BaseModel):
    """Schema for estimation search parameters"""
    folio: Optional[str] = Field(None, description="Search by folio")
    client_name: Optional[str] = Field(None, description="Search by client name (partial match)")
    project_name: Optional[str] = Field(None, description="Search by project name (partial match)")
    created_by: Optional[int] = Field(None, description="Filter by creator user ID")
    status: Optional[EstimationStatus] = Field(None, description="Filter by status")
    date_from: Optional[date] = Field(None, description="Filter from date")
    date_to: Optional[date] = Field(None, description="Filter to date")
    skip: int = Field(default=0, ge=0, description="Number of records to skip (pagination)")
    limit: int = Field(default=20, ge=1, le=100, description="Maximum number of records to return")
    
    class Config:
        json_schema_extra = {
            "example": {
                "client_name": "ABC",
                "status": "active",
                "date_from": "2024-01-01",
                "date_to": "2024-12-31",
                "skip": 0,
                "limit": 20
            }
        }

# Made with Bob
