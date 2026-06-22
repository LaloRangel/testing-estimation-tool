"""
Pytest Configuration and Fixtures
Shared test fixtures and configuration for all tests
"""

import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.models import User, Parameter, Activity
from app.utils.security import get_password_hash
from main import app

# Use in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db() -> Generator[Session, None, None]:
    """
    Create a fresh database for each test
    """
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db: Session) -> Generator[TestClient, None, None]:
    """
    Create a test client with database dependency override
    """
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_manager_user(db: Session) -> User:
    """
    Create a test manager user
    """
    user = User(
        username="testmanager",
        email="testmanager@test.com",
        full_name="Test Manager",
        hashed_password=get_password_hash("TestPass123!"),
        role="test_manager",
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def tester_user(db: Session) -> User:
    """
    Create a tester user
    """
    user = User(
        username="tester",
        email="tester@test.com",
        full_name="Test Tester",
        hashed_password=get_password_hash("TestPass123!"),
        role="tester",
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def inactive_user(db: Session) -> User:
    """
    Create an inactive user
    """
    user = User(
        username="inactive",
        email="inactive@test.com",
        full_name="Inactive User",
        hashed_password=get_password_hash("TestPass123!"),
        role="tester",
        is_active=False
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def test_manager_token(client: TestClient, test_manager_user: User) -> str:
    """
    Get authentication token for test manager
    """
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "testmanager",
            "password": "TestPass123!"
        }
    )
    return response.json()["access_token"]


@pytest.fixture
def tester_token(client: TestClient, tester_user: User) -> str:
    """
    Get authentication token for tester
    """
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "tester",
            "password": "TestPass123!"
        }
    )
    return response.json()["access_token"]


@pytest.fixture
def auth_headers_manager(test_manager_token: str) -> dict:
    """
    Get authorization headers for test manager
    """
    return {"Authorization": f"Bearer {test_manager_token}"}


@pytest.fixture
def auth_headers_tester(tester_token: str) -> dict:
    """
    Get authorization headers for tester
    """
    return {"Authorization": f"Bearer {tester_token}"}


@pytest.fixture
def sample_parameters(db: Session, test_manager_user: User) -> list[Parameter]:
    """
    Create sample effort parameters
    """
    parameters = [
        # Requirements Analysis
        Parameter(parameter_type="requirements_analysis", complexity="low", effort_hours=1.0, updated_by=test_manager_user.id),
        Parameter(parameter_type="requirements_analysis", complexity="medium", effort_hours=2.0, updated_by=test_manager_user.id),
        Parameter(parameter_type="requirements_analysis", complexity="high", effort_hours=4.0, updated_by=test_manager_user.id),
        Parameter(parameter_type="requirements_analysis", complexity="very_high", effort_hours=8.0, updated_by=test_manager_user.id),
        
        # Test Case Design
        Parameter(parameter_type="test_case_design", complexity="low", effort_hours=0.5, updated_by=test_manager_user.id),
        Parameter(parameter_type="test_case_design", complexity="medium", effort_hours=1.0, updated_by=test_manager_user.id),
        Parameter(parameter_type="test_case_design", complexity="high", effort_hours=2.0, updated_by=test_manager_user.id),
        Parameter(parameter_type="test_case_design", complexity="very_high", effort_hours=4.0, updated_by=test_manager_user.id),
        
        # Test Case Execution
        Parameter(parameter_type="test_case_execution", complexity="low", effort_hours=0.25, updated_by=test_manager_user.id),
        Parameter(parameter_type="test_case_execution", complexity="medium", effort_hours=0.5, updated_by=test_manager_user.id),
        Parameter(parameter_type="test_case_execution", complexity="high", effort_hours=1.0, updated_by=test_manager_user.id),
        Parameter(parameter_type="test_case_execution", complexity="very_high", effort_hours=2.0, updated_by=test_manager_user.id),
        
        # Test Data Creation
        Parameter(parameter_type="test_data_creation", complexity="low", effort_hours=0.5, updated_by=test_manager_user.id),
        Parameter(parameter_type="test_data_creation", complexity="medium", effort_hours=1.0, updated_by=test_manager_user.id),
        Parameter(parameter_type="test_data_creation", complexity="high", effort_hours=2.0, updated_by=test_manager_user.id),
        Parameter(parameter_type="test_data_creation", complexity="very_high", effort_hours=4.0, updated_by=test_manager_user.id),
    ]
    
    for param in parameters:
        db.add(param)
    db.commit()
    
    for param in parameters:
        db.refresh(param)
    
    return parameters


@pytest.fixture
def sample_activities(db: Session, test_manager_user: User) -> list[Activity]:
    """
    Create sample additional activities
    """
    activities = [
        Activity(name="Test Planning", description="Create test strategy and plan", is_active=True, updated_by=test_manager_user.id),
        Activity(name="Test Environment Setup", description="Configure test environments", is_active=True, updated_by=test_manager_user.id),
        Activity(name="Defect Management", description="Log and track defects", is_active=True, updated_by=test_manager_user.id),
        Activity(name="Test Reporting", description="Create test reports", is_active=True, updated_by=test_manager_user.id),
        Activity(name="UAT Support", description="Support UAT activities", is_active=True, updated_by=test_manager_user.id),
    ]
    
    for activity in activities:
        db.add(activity)
    db.commit()
    
    for activity in activities:
        db.refresh(activity)
    
    return activities


@pytest.fixture
def sample_estimation_data() -> dict:
    """
    Sample data for creating an estimation
    """
    return {
        "client_name": "Test Client Inc.",
        "project_name": "Test Project",
        "description": "Sample estimation for testing",
        "regression_percentage": 20.0,
        "retest_percentage": 15.0,
        "uat_support_percentage": 10.0,
        "functionalities": [
            {
                "name": "User Authentication",
                "test_cases_low": 10,
                "test_cases_medium": 5,
                "test_cases_high": 3,
                "test_cases_very_high": 1
            },
            {
                "name": "Data Management",
                "test_cases_low": 8,
                "test_cases_medium": 6,
                "test_cases_high": 4,
                "test_cases_very_high": 2
            }
        ],
        "test_data": {
            "data_low": 5,
            "data_medium": 3,
            "data_high": 2,
            "data_very_high": 1
        },
        "activities": [
            {"activity_id": 1, "minutes": 120},
            {"activity_id": 2, "minutes": 180},
            {"activity_id": 3, "minutes": 240}
        ]
    }

# Made with Bob
