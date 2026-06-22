"""
Activity Management Endpoints
Handles CRUD operations for additional activities (Test Manager only)
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.activity import (
    ActivityCreate,
    ActivityUpdate,
    ActivityResponse,
    ActivityHistoryResponse
)
from app.models.user import User
from app.models.activity import Activity, ActivityHistory, ActivityActionType
from app.models.audit import AuditLog, ActionType, EntityType
from app.utils.security import get_current_active_user, require_test_manager

router = APIRouter()


@router.get("/", response_model=List[ActivityResponse], summary="Get All Activities")
async def get_activities(
    is_active: bool = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all activities with optional filtering
    
    - **is_active**: Filter by active status (optional)
    
    Returns list of activities
    """
    query = db.query(Activity)
    
    if is_active is not None:
        query = query.filter(Activity.is_active == is_active)
    
    activities = query.order_by(Activity.activity_name).all()
    return [ActivityResponse.from_orm(a) for a in activities]


@router.post("/", response_model=ActivityResponse, status_code=status.HTTP_201_CREATED, summary="Create Activity")
async def create_activity(
    activity: ActivityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_test_manager)  # Test Manager only
):
    """
    Create a new activity (Test Manager only)
    
    Returns created activity
    """
    # Check if activity name already exists
    existing = db.query(Activity).filter(Activity.activity_name == activity.activity_name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Activity with name '{activity.activity_name}' already exists"
        )
    
    # Create new activity
    new_activity = Activity(
        activity_name=activity.activity_name,
        description=activity.description,
        is_active=True,
        updated_by=current_user.user_id
    )
    db.add(new_activity)
    db.flush()
    
    # Create history record
    history = ActivityHistory(
        activity_id=new_activity.activity_id,
        action_type=ActivityActionType.CREATED,
        new_value=f'{{"activity_name": "{activity.activity_name}"}}',
        changed_by=current_user.user_id
    )
    db.add(history)
    
    # Log in audit trail
    audit_log = AuditLog(
        user_id=current_user.user_id,
        action_type=ActionType.CREATE,
        entity_type=EntityType.ACTIVITY,
        entity_id=new_activity.activity_id,
        details={"activity_name": activity.activity_name}
    )
    db.add(audit_log)
    
    db.commit()
    db.refresh(new_activity)
    
    return ActivityResponse.from_orm(new_activity)


# Additional endpoints: update, delete, get by ID, get history
# (Implementation similar to parameters.py)

# Made with Bob
