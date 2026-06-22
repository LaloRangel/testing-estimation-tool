"""
Unit Tests for Database Models
Tests for User, Parameter, Activity, Estimation, and AuditLog models
"""

import pytest
from datetime import datetime
from sqlalchemy.orm import Session

from app.models import User, Parameter, ParameterHistory, Activity, ActivityHistory
from app.models import Estimation, EstimationFunctionality, EstimationActivity
from app.models import EstimationParameter, EstimationDocument, AuditLog
from app.utils.security import get_password_hash, verify_password


class TestUserModel:
    """Tests for User model"""
    
    def test_create_user(self, db: Session):
        """Test creating a user"""
        user = User(
            username="testuser",
            email="test@example.com",
            full_name="Test User",
            hashed_password=get_password_hash("password123"),
            role="tester",
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        assert user.id is not None
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.role == "tester"
        assert user.is_active is True
        assert user.created_at is not None
        assert verify_password("password123", user.hashed_password)
    
    def test_user_is_test_manager(self, db: Session):
        """Test is_test_manager method"""
        manager = User(
            username="manager",
            email="manager@example.com",
            hashed_password=get_password_hash("pass"),
            role="test_manager"
        )
        tester = User(
            username="tester",
            email="tester@example.com",
            hashed_password=get_password_hash("pass"),
            role="tester"
        )
        
        assert manager.is_test_manager() is True
        assert tester.is_test_manager() is False
    
    def test_user_can_configure_parameters(self, db: Session):
        """Test can_configure_parameters method"""
        manager = User(
            username="manager",
            email="manager@example.com",
            hashed_password=get_password_hash("pass"),
            role="test_manager"
        )
        tester = User(
            username="tester",
            email="tester@example.com",
            hashed_password=get_password_hash("pass"),
            role="tester"
        )
        
        assert manager.can_configure_parameters() is True
        assert tester.can_configure_parameters() is False
    
    def test_user_unique_username(self, db: Session):
        """Test username uniqueness constraint"""
        user1 = User(
            username="duplicate",
            email="user1@example.com",
            hashed_password=get_password_hash("pass"),
            role="tester"
        )
        db.add(user1)
        db.commit()
        
        user2 = User(
            username="duplicate",
            email="user2@example.com",
            hashed_password=get_password_hash("pass"),
            role="tester"
        )
        db.add(user2)
        
        with pytest.raises(Exception):  # Should raise IntegrityError
            db.commit()


class TestParameterModel:
    """Tests for Parameter model"""
    
    def test_create_parameter(self, db: Session, test_manager_user: User):
        """Test creating a parameter"""
        param = Parameter(
            parameter_type="test_case_design",
            complexity="medium",
            effort_hours=2.5,
            updated_by=test_manager_user.id
        )
        db.add(param)
        db.commit()
        db.refresh(param)
        
        assert param.id is not None
        assert param.parameter_type == "test_case_design"
        assert param.complexity == "medium"
        assert param.effort_hours == 2.5
        assert param.updated_by == test_manager_user.id
        assert param.updated_at is not None
    
    def test_parameter_unique_constraint(self, db: Session, test_manager_user: User):
        """Test unique constraint on parameter_type and complexity"""
        param1 = Parameter(
            parameter_type="test_case_design",
            complexity="low",
            effort_hours=1.0,
            updated_by=test_manager_user.id
        )
        db.add(param1)
        db.commit()
        
        param2 = Parameter(
            parameter_type="test_case_design",
            complexity="low",
            effort_hours=2.0,
            updated_by=test_manager_user.id
        )
        db.add(param2)
        
        with pytest.raises(Exception):  # Should raise IntegrityError
            db.commit()
    
    def test_parameter_history_relationship(self, db: Session, test_manager_user: User):
        """Test relationship with ParameterHistory"""
        param = Parameter(
            parameter_type="test_case_execution",
            complexity="high",
            effort_hours=1.5,
            updated_by=test_manager_user.id
        )
        db.add(param)
        db.commit()
        db.refresh(param)
        
        # Create history entry
        history = ParameterHistory(
            parameter_id=param.id,
            parameter_type=param.parameter_type,
            complexity=param.complexity,
            old_value=1.0,
            new_value=1.5,
            changed_by=test_manager_user.id
        )
        db.add(history)
        db.commit()
        
        assert len(param.history) == 1
        assert param.history[0].old_value == 1.0
        assert param.history[0].new_value == 1.5


class TestActivityModel:
    """Tests for Activity model"""
    
    def test_create_activity(self, db: Session, test_manager_user: User):
        """Test creating an activity"""
        activity = Activity(
            name="Test Planning",
            description="Create test strategy and plan",
            is_active=True,
            updated_by=test_manager_user.id
        )
        db.add(activity)
        db.commit()
        db.refresh(activity)
        
        assert activity.id is not None
        assert activity.name == "Test Planning"
        assert activity.description == "Create test strategy and plan"
        assert activity.is_active is True
        assert activity.updated_by == test_manager_user.id
        assert activity.updated_at is not None
    
    def test_activity_unique_name(self, db: Session, test_manager_user: User):
        """Test unique constraint on activity name"""
        activity1 = Activity(
            name="Duplicate Activity",
            is_active=True,
            updated_by=test_manager_user.id
        )
        db.add(activity1)
        db.commit()
        
        activity2 = Activity(
            name="Duplicate Activity",
            is_active=True,
            updated_by=test_manager_user.id
        )
        db.add(activity2)
        
        with pytest.raises(Exception):  # Should raise IntegrityError
            db.commit()
    
    def test_activity_deactivation(self, db: Session, test_manager_user: User):
        """Test deactivating an activity"""
        activity = Activity(
            name="Test Activity",
            is_active=True,
            updated_by=test_manager_user.id
        )
        db.add(activity)
        db.commit()
        
        activity.is_active = False
        db.commit()
        db.refresh(activity)
        
        assert activity.is_active is False


class TestEstimationModel:
    """Tests for Estimation model"""
    
    def test_create_estimation(self, db: Session, test_manager_user: User):
        """Test creating an estimation"""
        estimation = Estimation(
            folio="EST-2024-001",
            client_name="Test Client",
            project_name="Test Project",
            description="Test estimation",
            total_test_cases=50,
            regression_percentage=20.0,
            retest_percentage=15.0,
            uat_support_percentage=10.0,
            total_design_hours=25.0,
            total_execution_hours=12.5,
            total_data_hours=5.0,
            total_regression_hours=2.5,
            total_retest_hours=1.875,
            total_activities_hours=5.0,
            total_hours=51.875,
            created_by=test_manager_user.id,
            status="active"
        )
        db.add(estimation)
        db.commit()
        db.refresh(estimation)
        
        assert estimation.id is not None
        assert estimation.folio == "EST-2024-001"
        assert estimation.client_name == "Test Client"
        assert estimation.total_hours == 51.875
        assert estimation.status == "active"
        assert estimation.created_at is not None
    
    def test_estimation_unique_folio(self, db: Session, test_manager_user: User):
        """Test unique constraint on folio"""
        est1 = Estimation(
            folio="EST-2024-001",
            client_name="Client 1",
            project_name="Project 1",
            total_test_cases=10,
            total_hours=10.0,
            created_by=test_manager_user.id
        )
        db.add(est1)
        db.commit()
        
        est2 = Estimation(
            folio="EST-2024-001",
            client_name="Client 2",
            project_name="Project 2",
            total_test_cases=20,
            total_hours=20.0,
            created_by=test_manager_user.id
        )
        db.add(est2)
        
        with pytest.raises(Exception):  # Should raise IntegrityError
            db.commit()
    
    def test_estimation_with_functionalities(self, db: Session, test_manager_user: User):
        """Test estimation with functionalities relationship"""
        estimation = Estimation(
            folio="EST-2024-002",
            client_name="Test Client",
            project_name="Test Project",
            total_test_cases=30,
            total_hours=30.0,
            created_by=test_manager_user.id
        )
        db.add(estimation)
        db.commit()
        db.refresh(estimation)
        
        # Add functionalities
        func1 = EstimationFunctionality(
            estimation_id=estimation.id,
            name="User Authentication",
            test_cases_low=10,
            test_cases_medium=5,
            test_cases_high=3,
            test_cases_very_high=1
        )
        func2 = EstimationFunctionality(
            estimation_id=estimation.id,
            name="Data Management",
            test_cases_low=8,
            test_cases_medium=3,
            test_cases_high=0,
            test_cases_very_high=0
        )
        db.add_all([func1, func2])
        db.commit()
        
        db.refresh(estimation)
        assert len(estimation.functionalities) == 2
        assert estimation.functionalities[0].name == "User Authentication"
        assert estimation.functionalities[1].name == "Data Management"


class TestEstimationParameterModel:
    """Tests for EstimationParameter (parameter snapshot) model"""
    
    def test_create_parameter_snapshot(self, db: Session, test_manager_user: User):
        """Test creating a parameter snapshot"""
        estimation = Estimation(
            folio="EST-2024-003",
            client_name="Test Client",
            project_name="Test Project",
            total_test_cases=10,
            total_hours=10.0,
            created_by=test_manager_user.id
        )
        db.add(estimation)
        db.commit()
        db.refresh(estimation)
        
        # Create parameter snapshot
        param_snapshot = EstimationParameter(
            estimation_id=estimation.id,
            parameter_type="test_case_design",
            complexity="medium",
            effort_hours=1.5
        )
        db.add(param_snapshot)
        db.commit()
        
        db.refresh(estimation)
        assert len(estimation.parameters_used) == 1
        assert estimation.parameters_used[0].parameter_type == "test_case_design"
        assert estimation.parameters_used[0].effort_hours == 1.5


class TestAuditLogModel:
    """Tests for AuditLog model"""
    
    def test_create_audit_log(self, db: Session, test_manager_user: User):
        """Test creating an audit log entry"""
        audit = AuditLog(
            user_id=test_manager_user.id,
            action="login",
            entity_type="user",
            entity_id=test_manager_user.id,
            details={"ip_address": "127.0.0.1"}
        )
        db.add(audit)
        db.commit()
        db.refresh(audit)
        
        assert audit.id is not None
        assert audit.user_id == test_manager_user.id
        assert audit.action == "login"
        assert audit.entity_type == "user"
        assert audit.details["ip_address"] == "127.0.0.1"
        assert audit.timestamp is not None
    
    def test_audit_log_relationship(self, db: Session, test_manager_user: User):
        """Test relationship with User"""
        audit = AuditLog(
            user_id=test_manager_user.id,
            action="parameter_updated",
            entity_type="parameter",
            entity_id=1,
            details={"old_value": 1.0, "new_value": 1.5}
        )
        db.add(audit)
        db.commit()
        db.refresh(audit)
        
        assert audit.user.username == test_manager_user.username
        assert audit.user.id == test_manager_user.id

# Made with Bob
