"""
Parameter Management Endpoints
Handles CRUD operations for effort parameters (Test Manager only)
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.parameter import (
    ParameterCreate,
    ParameterUpdate,
    ParameterResponse,
    ParameterHistoryResponse
)
from app.models.user import User
from app.models.parameter import Parameter, ParameterHistory, ParameterType, ComplexityLevel
from app.models.audit import AuditLog, ActionType, EntityType
from app.utils.security import get_current_active_user, require_test_manager

router = APIRouter()


@router.get("/", response_model=List[ParameterResponse], summary="Get All Parameters")
async def get_parameters(
    parameter_type: ParameterType = None,
    is_active: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all parameters with optional filtering
    
    - **parameter_type**: Filter by parameter type (optional)
    - **is_active**: Filter by active status (default: True)
    
    Returns list of parameters
    """
    query = db.query(Parameter)
    
    if parameter_type:
        query = query.filter(Parameter.parameter_type == parameter_type)
    
    if is_active is not None:
        query = query.filter(Parameter.is_active == is_active)
    
    parameters = query.all()
    return [ParameterResponse.from_orm(p) for p in parameters]


@router.get("/{parameter_id}", response_model=ParameterResponse, summary="Get Parameter by ID")
async def get_parameter(
    parameter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a specific parameter by ID
    
    Returns parameter details
    """
    parameter = db.query(Parameter).filter(Parameter.parameter_id == parameter_id).first()
    
    if not parameter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Parameter with ID {parameter_id} not found"
        )
    
    return ParameterResponse.from_orm(parameter)


@router.put("/{parameter_id}", response_model=ParameterResponse, summary="Update Parameter")
async def update_parameter(
    parameter_id: int,
    parameter_update: ParameterUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_test_manager)  # Test Manager only
):
    """
    Update a parameter (Test Manager only)
    
    - Creates history record of the change
    - Logs the update in audit trail
    
    Returns updated parameter
    """
    # Get existing parameter
    parameter = db.query(Parameter).filter(Parameter.parameter_id == parameter_id).first()
    
    if not parameter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Parameter with ID {parameter_id} not found"
        )
    
    # Store old value for history
    old_value = parameter.effort_hours
    
    # Update parameter
    parameter.effort_hours = parameter_update.effort_hours
    parameter.updated_by = current_user.user_id
    
    # Create history record
    history = ParameterHistory(
        parameter_id=parameter.parameter_id,
        parameter_type=parameter.parameter_type,
        complexity_level=parameter.complexity_level,
        old_value=old_value,
        new_value=parameter_update.effort_hours,
        changed_by=current_user.user_id,
        change_reason=parameter_update.change_reason
    )
    db.add(history)
    
    # Log in audit trail
    audit_log = AuditLog(
        user_id=current_user.user_id,
        action_type=ActionType.UPDATE,
        entity_type=EntityType.PARAMETER,
        entity_id=parameter.parameter_id,
        details={
            "parameter_type": parameter.parameter_type.value,
            "complexity_level": parameter.complexity_level.value,
            "old_value": float(old_value),
            "new_value": float(parameter_update.effort_hours),
            "change_reason": parameter_update.change_reason
        }
    )
    db.add(audit_log)
    
    db.commit()
    db.refresh(parameter)
    
    return ParameterResponse.from_orm(parameter)


@router.get("/{parameter_id}/history", response_model=List[ParameterHistoryResponse], summary="Get Parameter History")
async def get_parameter_history(
    parameter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_test_manager)  # Test Manager only
):
    """
    Get change history for a parameter (Test Manager only)
    
    Returns list of all changes made to the parameter
    """
    history = db.query(ParameterHistory)\
        .filter(ParameterHistory.parameter_id == parameter_id)\
        .order_by(ParameterHistory.changed_at.desc())\
        .all()
    
    return [ParameterHistoryResponse.from_orm(h) for h in history]


@router.get("/history/all", response_model=List[ParameterHistoryResponse], summary="Get All Parameter History")
async def get_all_parameter_history(
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_test_manager)  # Test Manager only
):
    """
    Get complete parameter change history (Test Manager only)
    
    - **limit**: Maximum number of records to return (default: 100)
    
    Returns list of all parameter changes
    """
    history = db.query(ParameterHistory)\
        .order_by(ParameterHistory.changed_at.desc())\
        .limit(limit)\
        .all()
    
    return [ParameterHistoryResponse.from_orm(h) for h in history]

# Made with Bob
