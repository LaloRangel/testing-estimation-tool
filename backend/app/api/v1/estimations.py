"""
Estimation Management Endpoints
Handles CRUD operations for test estimations
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.estimation import (
    EstimationCreate,
    EstimationUpdate,
    EstimationResponse,
    EstimationSummary,
    EstimationSearchParams
)
from app.models.user import User
from app.models.estimation import Estimation, EstimationStatus
from app.models.audit import AuditLog, ActionType, EntityType
from app.utils.security import get_current_active_user

router = APIRouter()


@router.get("/", response_model=List[EstimationSummary], summary="Search Estimations")
async def search_estimations(
    search_params: EstimationSearchParams = Depends(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Search and filter estimations
    
    Supports filtering by:
    - Folio
    - Client name (partial match)
    - Project name (partial match)
    - Creator
    - Status
    - Date range
    
    Returns paginated list of estimation summaries
    """
    query = db.query(Estimation)
    
    # Apply filters
    if search_params.folio:
        query = query.filter(Estimation.folio == search_params.folio)
    
    if search_params.client_name:
        query = query.filter(Estimation.client_name.ilike(f"%{search_params.client_name}%"))
    
    if search_params.project_name:
        query = query.filter(Estimation.project_name.ilike(f"%{search_params.project_name}%"))
    
    if search_params.created_by:
        query = query.filter(Estimation.created_by == search_params.created_by)
    
    if search_params.status:
        query = query.filter(Estimation.status == search_params.status)
    
    if search_params.date_from:
        query = query.filter(Estimation.created_at >= search_params.date_from)
    
    if search_params.date_to:
        query = query.filter(Estimation.created_at <= search_params.date_to)
    
    # Order by creation date (newest first)
    query = query.order_by(Estimation.created_at.desc())
    
    # Apply pagination
    estimations = query.offset(search_params.skip).limit(search_params.limit).all()
    
    return [EstimationSummary.from_orm(e) for e in estimations]


@router.post("/", response_model=EstimationResponse, status_code=status.HTTP_201_CREATED, summary="Create Estimation")
async def create_estimation(
    estimation: EstimationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a new estimation
    
    - Generates unique folio
    - Calculates all effort values
    - Creates parameter snapshot
    - Logs creation in audit trail
    
    Returns created estimation with all calculated values
    """
    # TODO: Implement calculation engine service
    # TODO: Generate unique folio
    # TODO: Create parameter snapshot
    # TODO: Calculate all values
    
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Estimation creation requires calculation engine service (to be implemented)"
    )


@router.get("/{estimation_id}", response_model=EstimationResponse, summary="Get Estimation by ID")
async def get_estimation(
    estimation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get complete estimation details by ID
    
    Returns estimation with all functionalities, activities, and calculated values
    """
    estimation = db.query(Estimation).filter(Estimation.estimation_id == estimation_id).first()
    
    if not estimation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Estimation with ID {estimation_id} not found"
        )
    
    # Log view action
    audit_log = AuditLog(
        user_id=current_user.user_id,
        action_type=ActionType.VIEW,
        entity_type=EntityType.ESTIMATION,
        entity_id=estimation_id,
        details={"folio": estimation.folio}
    )
    db.add(audit_log)
    db.commit()
    
    return EstimationResponse.from_orm(estimation)


# Additional endpoints to be implemented:
# - PUT /{estimation_id} - Update estimation
# - POST /{estimation_id}/duplicate - Duplicate estimation
# - GET /{estimation_id}/pdf - Generate PDF
# - POST /{estimation_id}/documents - Upload document
# - DELETE /{estimation_id}/documents/{document_id} - Delete document

# Made with Bob
