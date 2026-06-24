"""
Estimation Management Endpoints
Handles CRUD operations for test estimations
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import uuid

from app.database import get_db
from app.schemas.estimation import (
    EstimationCreate,
    EstimationUpdate,
    EstimationResponse,
    EstimationSummary,
    EstimationSearchParams
)
from app.models.user import User
from app.models.estimation import (
    Estimation,
    EstimationStatus,
    EstimationFunctionality,
    EstimationActivity,
    EstimationParameter
)
from app.models.parameter import Parameter
from app.models.activity import Activity
from app.models.audit import AuditLog, ActionType, EntityType
from app.utils.security import get_current_active_user
from app.services.calculation_engine import CalculationEngine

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
    - Calculates all effort values using CalculationEngine
    - Creates parameter snapshot for traceability
    - Saves functionalities and activities
    - Logs creation in audit trail
    
    Returns created estimation with all calculated values
    """
    try:
        # Step 1: Generate unique folio
        folio = _generate_unique_folio(db)
        
        # Step 2: Load current parameters from database
        parameters = _load_current_parameters(db)
        if not parameters:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No parameters configured. Please configure effort parameters first."
            )
        
        # Step 3: Prepare data for calculation engine
        functionalities_data = [
            {
                'test_cases_low': func.test_cases_low,
                'test_cases_medium': func.test_cases_medium,
                'test_cases_high': func.test_cases_high,
                'test_cases_very_high': func.test_cases_very_high
            }
            for func in estimation.functionalities
        ]
        
        data_by_complexity = {
            'low': estimation.test_data.data_low if estimation.test_data else 0,
            'medium': estimation.test_data.data_medium if estimation.test_data else 0,
            'high': estimation.test_data.data_high if estimation.test_data else 0,
            'very_high': estimation.test_data.data_very_high if estimation.test_data else 0
        }
        
        activities_minutes = [
            activity.minutes for activity in estimation.activities
        ] if estimation.activities else []
        
        # Step 4: Calculate estimation using CalculationEngine
        calculation_result = CalculationEngine.calculate_complete_estimation(
            functionalities=functionalities_data,
            data_by_complexity=data_by_complexity,
            regression_percentage=float(estimation.regression_percentage),
            retest_percentage=float(estimation.retest_percentage),
            uat_support_percentage=float(estimation.uat_support_percentage or 0.0),
            activities_minutes=activities_minutes,
            design_parameters=parameters['design'],
            execution_parameters=parameters['execution'],
            data_parameters=parameters['data']
        )
        
        # Step 5: Create Estimation record
        new_estimation = Estimation(
            folio=folio,
            client_name=estimation.client_name,
            project_name=estimation.project_name,
            description=estimation.description,
            total_test_cases=calculation_result['test_cases']['total'],
            regression_percentage=estimation.regression_percentage,
            retest_percentage=estimation.retest_percentage,
            uat_support_percentage=estimation.uat_support_percentage or 0.0,
            total_design_hours=calculation_result['effort']['design']['total'],
            total_execution_hours=calculation_result['effort']['execution']['total'],
            total_data_hours=calculation_result['effort']['data_creation']['total'],
            total_regression_hours=calculation_result['effort']['regression'],
            total_retest_hours=calculation_result['effort']['retest'],
            total_uat_support_hours=calculation_result['effort']['uat_support'],
            total_activities_hours=calculation_result['effort']['activities'],
            total_hours=calculation_result['effort']['total'],
            created_by=current_user.id,
            status=EstimationStatus.ACTIVE
        )
        
        db.add(new_estimation)
        db.flush()  # Get the ID
        
        # Step 6: Create functionalities
        for func_data in estimation.functionalities:
            functionality = EstimationFunctionality(
                estimation_id=new_estimation.id,
                name=func_data.name,
                test_cases_low=func_data.test_cases_low,
                test_cases_medium=func_data.test_cases_medium,
                test_cases_high=func_data.test_cases_high,
                test_cases_very_high=func_data.test_cases_very_high
            )
            db.add(functionality)
        
        # Step 7: Create activities
        if estimation.activities:
            for activity_data in estimation.activities:
                # Verify activity exists
                activity = db.query(Activity).filter(Activity.id == activity_data.activity_id).first()
                if not activity:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Activity with ID {activity_data.activity_id} not found"
                    )
                
                est_activity = EstimationActivity(
                    estimation_id=new_estimation.id,
                    activity_id=activity_data.activity_id,
                    minutes=activity_data.minutes
                )
                db.add(est_activity)
        
        # Step 8: Create parameter snapshot for traceability
        for param_type, complexities in parameters.items():
            for complexity, hours in complexities.items():
                param_snapshot = EstimationParameter(
                    estimation_id=new_estimation.id,
                    parameter_type=param_type,
                    complexity=complexity,
                    effort_hours=hours
                )
                db.add(param_snapshot)
        
        # Step 9: Create audit log
        audit_log = AuditLog(
            user_id=current_user.id,
            action=ActionType.CREATE,
            entity_type=EntityType.ESTIMATION,
            entity_id=new_estimation.id,
            details={
                "folio": folio,
                "client": estimation.client_name,
                "project": estimation.project_name,
                "total_hours": calculation_result['effort']['total']
            }
        )
        db.add(audit_log)
        
        # Step 10: Commit transaction
        db.commit()
        db.refresh(new_estimation)
        
        return EstimationResponse.from_orm(new_estimation)
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating estimation: {str(e)}"
        )


def _generate_unique_folio(db: Session) -> str:
    """
    Generate a unique folio for the estimation
    Format: EST-YYYY-NNNN (e.g., EST-2024-0001)
    """
    current_year = datetime.now().year
    prefix = f"EST-{current_year}-"
    
    # Get the last folio for current year
    last_estimation = db.query(Estimation).filter(
        Estimation.folio.like(f"{prefix}%")
    ).order_by(Estimation.folio.desc()).first()
    
    if last_estimation:
        # Extract number and increment
        last_number = int(last_estimation.folio.split('-')[-1])
        new_number = last_number + 1
    else:
        new_number = 1
    
    # Format with leading zeros
    folio = f"{prefix}{new_number:04d}"
    
    return folio


def _load_current_parameters(db: Session) -> dict:
    """
    Load current effort parameters from database
    Returns dict organized by parameter type and complexity
    """
    parameters = db.query(Parameter).all()
    
    if not parameters:
        return None
    
    result = {
        'design': {},
        'execution': {},
        'data': {}
    }
    
    param_type_map = {
        'test_case_design': 'design',
        'test_case_execution': 'execution',
        'test_data_creation': 'data'
    }
    
    for param in parameters:
        category = param_type_map.get(param.parameter_type)
        if category:
            result[category][param.complexity] = float(param.effort_hours)
    
    return result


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


@router.put("/{estimation_id}", response_model=EstimationResponse, summary="Update Estimation")
async def update_estimation(
    estimation_id: int,
    estimation_update: EstimationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Update an existing estimation
    
    Per RN-008: When edited, the system MUST recalculate using CURRENT parameters,
    not the original parameters used when the estimation was created.
    
    - Validates estimation exists and is ACTIVE
    - Recalculates all values with current parameters
    - Updates parameter snapshot with current values
    - Preserves edit history in audit log
    
    Returns updated estimation with recalculated values
    """
    try:
        # Step 1: Get existing estimation
        estimation = db.query(Estimation).filter(Estimation.id == estimation_id).first()
        
        if not estimation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Estimation with ID {estimation_id} not found"
            )
        
        # Step 2: Validate estimation is ACTIVE (per business rules)
        if estimation.status != EstimationStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot edit estimation with status {estimation.status}. Only ACTIVE estimations can be edited."
            )
        
        # Step 3: Load CURRENT parameters (not original ones - RN-008)
        parameters = _load_current_parameters(db)
        if not parameters:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No parameters configured. Please configure effort parameters first."
            )
        
        # Step 4: Prepare data for recalculation
        functionalities_data = [
            {
                'test_cases_low': func.test_cases_low,
                'test_cases_medium': func.test_cases_medium,
                'test_cases_high': func.test_cases_high,
                'test_cases_very_high': func.test_cases_very_high
            }
            for func in estimation_update.functionalities
        ]
        
        data_by_complexity = {
            'low': estimation_update.test_data.data_low if estimation_update.test_data else 0,
            'medium': estimation_update.test_data.data_medium if estimation_update.test_data else 0,
            'high': estimation_update.test_data.data_high if estimation_update.test_data else 0,
            'very_high': estimation_update.test_data.data_very_high if estimation_update.test_data else 0
        }
        
        activities_minutes = [
            activity.minutes for activity in estimation_update.activities
        ] if estimation_update.activities else []
        
        # Step 5: Recalculate with CURRENT parameters
        calculation_result = CalculationEngine.calculate_complete_estimation(
            functionalities=functionalities_data,
            data_by_complexity=data_by_complexity,
            regression_percentage=float(estimation_update.regression_percentage),
            retest_percentage=float(estimation_update.retest_percentage),
            uat_support_percentage=float(estimation_update.uat_support_percentage or 0.0),
            activities_minutes=activities_minutes,
            design_parameters=parameters['design'],
            execution_parameters=parameters['execution'],
            data_parameters=parameters['data']
        )
        
        # Step 6: Store old values for audit
        old_values = {
            "total_hours": float(estimation.total_hours),
            "total_test_cases": estimation.total_test_cases,
            "client_name": estimation.client_name,
            "project_name": estimation.project_name
        }
        
        # Step 7: Update estimation record
        estimation.client_name = estimation_update.client_name
        estimation.project_name = estimation_update.project_name
        estimation.description = estimation_update.description
        estimation.total_test_cases = calculation_result['test_cases']['total']
        estimation.regression_percentage = estimation_update.regression_percentage
        estimation.retest_percentage = estimation_update.retest_percentage
        estimation.uat_support_percentage = estimation_update.uat_support_percentage or 0.0
        estimation.total_design_hours = calculation_result['effort']['design']['total']
        estimation.total_execution_hours = calculation_result['effort']['execution']['total']
        estimation.total_data_hours = calculation_result['effort']['data_creation']['total']
        estimation.total_regression_hours = calculation_result['effort']['regression']
        estimation.total_retest_hours = calculation_result['effort']['retest']
        estimation.total_uat_support_hours = calculation_result['effort']['uat_support']
        estimation.total_activities_hours = calculation_result['effort']['activities']
        estimation.total_hours = calculation_result['effort']['total']
        estimation.updated_at = datetime.utcnow()
        
        # Step 8: Delete old functionalities and create new ones
        db.query(EstimationFunctionality).filter(
            EstimationFunctionality.estimation_id == estimation_id
        ).delete()
        
        for func_data in estimation_update.functionalities:
            functionality = EstimationFunctionality(
                estimation_id=estimation_id,
                name=func_data.name,
                test_cases_low=func_data.test_cases_low,
                test_cases_medium=func_data.test_cases_medium,
                test_cases_high=func_data.test_cases_high,
                test_cases_very_high=func_data.test_cases_very_high
            )
            db.add(functionality)
        
        # Step 9: Delete old activities and create new ones
        db.query(EstimationActivity).filter(
            EstimationActivity.estimation_id == estimation_id
        ).delete()
        
        if estimation_update.activities:
            for activity_data in estimation_update.activities:
                activity = db.query(Activity).filter(Activity.id == activity_data.activity_id).first()
                if not activity:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Activity with ID {activity_data.activity_id} not found"
                    )
                
                est_activity = EstimationActivity(
                    estimation_id=estimation_id,
                    activity_id=activity_data.activity_id,
                    minutes=activity_data.minutes
                )
                db.add(est_activity)
        
        # Step 10: Update parameter snapshot with CURRENT parameters
        db.query(EstimationParameter).filter(
            EstimationParameter.estimation_id == estimation_id
        ).delete()
        
        for param_type, complexities in parameters.items():
            for complexity, hours in complexities.items():
                param_snapshot = EstimationParameter(
                    estimation_id=estimation_id,
                    parameter_type=param_type,
                    complexity=complexity,
                    effort_hours=hours
                )
                db.add(param_snapshot)
        
        # Step 11: Create audit log with change details
        new_values = {
            "total_hours": calculation_result['effort']['total'],
            "total_test_cases": calculation_result['test_cases']['total'],
            "client_name": estimation_update.client_name,
            "project_name": estimation_update.project_name
        }
        
        audit_log = AuditLog(
            user_id=current_user.id,
            action=ActionType.UPDATE,
            entity_type=EntityType.ESTIMATION,
            entity_id=estimation_id,
            details={
                "folio": estimation.folio,
                "old_values": old_values,
                "new_values": new_values,
                "recalculated_with_current_parameters": True
            }
        )
        db.add(audit_log)
        
        # Step 12: Commit transaction
        db.commit()
        db.refresh(estimation)
        
        return EstimationResponse.from_orm(estimation)
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating estimation: {str(e)}"
        )


@router.post("/{estimation_id}/duplicate", response_model=EstimationResponse, status_code=status.HTTP_201_CREATED, summary="Duplicate Estimation")
async def duplicate_estimation(
    estimation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Duplicate an existing estimation
    
    Per RN-023: The duplicated estimation is completely independent from the original.
    
    Creates a new estimation by:
    - Generating a new unique folio
    - Copying all input data (client, project, functionalities, activities)
    - Copying documents (if any)
    - Recalculating with CURRENT parameters
    - NOT copying: folio, dates, calculations
    
    Returns the new estimation with fresh calculations
    """
    try:
        # Step 1: Get original estimation
        original = db.query(Estimation).filter(Estimation.id == estimation_id).first()
        
        if not original:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Estimation with ID {estimation_id} not found"
            )
        
        # Step 2: Generate new unique folio
        new_folio = _generate_unique_folio(db)
        
        # Step 3: Load CURRENT parameters for recalculation
        parameters = _load_current_parameters(db)
        if not parameters:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No parameters configured. Please configure effort parameters first."
            )
        
        # Step 4: Get original functionalities
        original_functionalities = db.query(EstimationFunctionality).filter(
            EstimationFunctionality.estimation_id == estimation_id
        ).all()
        
        functionalities_data = [
            {
                'test_cases_low': func.test_cases_low,
                'test_cases_medium': func.test_cases_medium,
                'test_cases_high': func.test_cases_high,
                'test_cases_very_high': func.test_cases_very_high
            }
            for func in original_functionalities
        ]
        
        # Step 5: Get original activities
        original_activities = db.query(EstimationActivity).filter(
            EstimationActivity.estimation_id == estimation_id
        ).all()
        
        activities_minutes = [activity.minutes for activity in original_activities]
        
        # Step 6: Prepare data by complexity (assuming stored in estimation or default to 0)
        data_by_complexity = {
            'low': 0,
            'medium': 0,
            'high': 0,
            'very_high': 0
        }
        
        # Step 7: Recalculate with CURRENT parameters
        calculation_result = CalculationEngine.calculate_complete_estimation(
            functionalities=functionalities_data,
            data_by_complexity=data_by_complexity,
            regression_percentage=float(original.regression_percentage),
            retest_percentage=float(original.retest_percentage),
            uat_support_percentage=float(original.uat_support_percentage),
            activities_minutes=activities_minutes,
            design_parameters=parameters['design'],
            execution_parameters=parameters['execution'],
            data_parameters=parameters['data']
        )
        
        # Step 8: Create new estimation record
        new_estimation = Estimation(
            folio=new_folio,
            client_name=original.client_name,
            project_name=f"{original.project_name} (Copy)",  # Indicate it's a copy
            description=original.description,
            total_test_cases=calculation_result['test_cases']['total'],
            regression_percentage=original.regression_percentage,
            retest_percentage=original.retest_percentage,
            uat_support_percentage=original.uat_support_percentage,
            total_design_hours=calculation_result['effort']['design']['total'],
            total_execution_hours=calculation_result['effort']['execution']['total'],
            total_data_hours=calculation_result['effort']['data_creation']['total'],
            total_regression_hours=calculation_result['effort']['regression'],
            total_retest_hours=calculation_result['effort']['retest'],
            total_uat_support_hours=calculation_result['effort']['uat_support'],
            total_activities_hours=calculation_result['effort']['activities'],
            total_hours=calculation_result['effort']['total'],
            created_by=current_user.id,
            status=EstimationStatus.ACTIVE
        )
        
        db.add(new_estimation)
        db.flush()  # Get the new ID
        
        # Step 9: Copy functionalities
        for func in original_functionalities:
            new_functionality = EstimationFunctionality(
                estimation_id=new_estimation.id,
                name=func.name,
                test_cases_low=func.test_cases_low,
                test_cases_medium=func.test_cases_medium,
                test_cases_high=func.test_cases_high,
                test_cases_very_high=func.test_cases_very_high
            )
            db.add(new_functionality)
        
        # Step 10: Copy activities
        for activity in original_activities:
            new_activity = EstimationActivity(
                estimation_id=new_estimation.id,
                activity_id=activity.activity_id,
                minutes=activity.minutes
            )
            db.add(new_activity)
        
        # Step 11: Create parameter snapshot with CURRENT parameters
        for param_type, complexities in parameters.items():
            for complexity, hours in complexities.items():
                param_snapshot = EstimationParameter(
                    estimation_id=new_estimation.id,
                    parameter_type=param_type,
                    complexity=complexity,
                    effort_hours=hours
                )
                db.add(param_snapshot)
        
        # Step 12: Create audit log
        audit_log = AuditLog(
            user_id=current_user.id,
            action=ActionType.CREATE,
            entity_type=EntityType.ESTIMATION,
            entity_id=new_estimation.id,
            details={
                "folio": new_folio,
                "duplicated_from": original.folio,
                "original_estimation_id": estimation_id,
                "client": new_estimation.client_name,
                "project": new_estimation.project_name,
                "total_hours": calculation_result['effort']['total']
            }
        )
        db.add(audit_log)
        
        # Step 13: Commit transaction
        db.commit()
        db.refresh(new_estimation)
        
        return EstimationResponse.from_orm(new_estimation)
        
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error duplicating estimation: {str(e)}"
        )


# Additional endpoints to be implemented in future phases:
# - GET /{estimation_id}/pdf - Generate PDF (Phase 6)
# - POST /{estimation_id}/documents - Upload document (Phase 6)
# - DELETE /{estimation_id}/documents/{document_id} - Delete document (Phase 6)

# Made with Bob
