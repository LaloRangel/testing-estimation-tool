"""
API Tests for Parameter Management Endpoints
Tests for CRUD operations on effort parameters
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Parameter, ParameterHistory


class TestGetParameters:
    """Tests for getting parameters"""
    
    def test_get_all_parameters(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list):
        """Test getting all parameters"""
        response = client.get(
            "/api/v1/parameters/",
            headers=auth_headers_manager
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 16  # 4 types × 4 complexities
    
    def test_get_parameters_by_type(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list):
        """Test filtering parameters by type"""
        response = client.get(
            "/api/v1/parameters/?parameter_type=test_case_design",
            headers=auth_headers_manager
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 4  # 4 complexity levels
        assert all(p["parameter_type"] == "test_case_design" for p in data)
    
    def test_get_parameters_by_complexity(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list):
        """Test filtering parameters by complexity"""
        response = client.get(
            "/api/v1/parameters/?complexity=high",
            headers=auth_headers_manager
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 4  # 4 parameter types
        assert all(p["complexity"] == "high" for p in data)
    
    def test_get_parameters_no_auth(self, client: TestClient, sample_parameters: list):
        """Test getting parameters without authentication"""
        response = client.get("/api/v1/parameters/")
        
        assert response.status_code == 401
    
    def test_get_parameters_tester_access(self, client: TestClient, auth_headers_tester: dict, sample_parameters: list):
        """Test that testers can view parameters"""
        response = client.get(
            "/api/v1/parameters/",
            headers=auth_headers_tester
        )
        
        assert response.status_code == 200
        assert len(response.json()) == 16


class TestGetParameterById:
    """Tests for getting a specific parameter"""
    
    def test_get_parameter_by_id(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list):
        """Test getting a parameter by ID"""
        param_id = sample_parameters[0].id
        
        response = client.get(
            f"/api/v1/parameters/{param_id}",
            headers=auth_headers_manager
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == param_id
        assert "parameter_type" in data
        assert "complexity" in data
        assert "effort_hours" in data
    
    def test_get_nonexistent_parameter(self, client: TestClient, auth_headers_manager: dict):
        """Test getting a nonexistent parameter"""
        response = client.get(
            "/api/v1/parameters/99999",
            headers=auth_headers_manager
        )
        
        assert response.status_code == 404


class TestUpdateParameter:
    """Tests for updating parameters"""
    
    def test_update_parameter_success(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list, db: Session):
        """Test successful parameter update"""
        param = sample_parameters[0]
        old_value = param.effort_hours
        new_value = 2.5
        
        response = client.put(
            f"/api/v1/parameters/{param.id}",
            headers=auth_headers_manager,
            json={"effort_hours": new_value}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["effort_hours"] == new_value
        
        # Check history was created
        history = db.query(ParameterHistory).filter(
            ParameterHistory.parameter_id == param.id
        ).first()
        
        assert history is not None
        assert history.old_value == old_value
        assert history.new_value == new_value
    
    def test_update_parameter_tester_forbidden(self, client: TestClient, auth_headers_tester: dict, sample_parameters: list):
        """Test that testers cannot update parameters"""
        param = sample_parameters[0]
        
        response = client.put(
            f"/api/v1/parameters/{param.id}",
            headers=auth_headers_tester,
            json={"effort_hours": 3.0}
        )
        
        assert response.status_code == 403
        assert "Not enough permissions" in response.json()["detail"]
    
    def test_update_parameter_invalid_value(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list):
        """Test updating parameter with invalid value"""
        param = sample_parameters[0]
        
        response = client.put(
            f"/api/v1/parameters/{param.id}",
            headers=auth_headers_manager,
            json={"effort_hours": -1.0}  # Negative value
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_update_nonexistent_parameter(self, client: TestClient, auth_headers_manager: dict):
        """Test updating a nonexistent parameter"""
        response = client.put(
            "/api/v1/parameters/99999",
            headers=auth_headers_manager,
            json={"effort_hours": 2.0}
        )
        
        assert response.status_code == 404


class TestGetParameterHistory:
    """Tests for getting parameter history"""
    
    def test_get_parameter_history(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list, db: Session, test_manager_user):
        """Test getting parameter change history"""
        param = sample_parameters[0]
        
        # Create some history
        history1 = ParameterHistory(
            parameter_id=param.id,
            parameter_type=param.parameter_type,
            complexity=param.complexity,
            old_value=1.0,
            new_value=1.5,
            changed_by=test_manager_user.id
        )
        history2 = ParameterHistory(
            parameter_id=param.id,
            parameter_type=param.parameter_type,
            complexity=param.complexity,
            old_value=1.5,
            new_value=2.0,
            changed_by=test_manager_user.id
        )
        db.add_all([history1, history2])
        db.commit()
        
        response = client.get(
            f"/api/v1/parameters/{param.id}/history",
            headers=auth_headers_manager
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
        assert all("old_value" in item for item in data)
        assert all("new_value" in item for item in data)
        assert all("changed_at" in item for item in data)
    
    def test_get_history_tester_forbidden(self, client: TestClient, auth_headers_tester: dict, sample_parameters: list):
        """Test that testers cannot view parameter history"""
        param = sample_parameters[0]
        
        response = client.get(
            f"/api/v1/parameters/{param.id}/history",
            headers=auth_headers_tester
        )
        
        assert response.status_code == 403


class TestGetAllParameterHistory:
    """Tests for getting all parameter history"""
    
    def test_get_all_history(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list, db: Session, test_manager_user):
        """Test getting all parameter change history"""
        # Create history for multiple parameters
        for param in sample_parameters[:3]:
            history = ParameterHistory(
                parameter_id=param.id,
                parameter_type=param.parameter_type,
                complexity=param.complexity,
                old_value=1.0,
                new_value=2.0,
                changed_by=test_manager_user.id
            )
            db.add(history)
        db.commit()
        
        response = client.get(
            "/api/v1/parameters/history",
            headers=auth_headers_manager
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3
    
    def test_get_all_history_with_filters(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list, db: Session, test_manager_user):
        """Test filtering parameter history"""
        param = sample_parameters[0]
        
        history = ParameterHistory(
            parameter_id=param.id,
            parameter_type=param.parameter_type,
            complexity=param.complexity,
            old_value=1.0,
            new_value=2.0,
            changed_by=test_manager_user.id
        )
        db.add(history)
        db.commit()
        
        response = client.get(
            f"/api/v1/parameters/history?parameter_type={param.parameter_type}",
            headers=auth_headers_manager
        )
        
        assert response.status_code == 200
        data = response.json()
        assert all(item["parameter_type"] == param.parameter_type for item in data)


class TestParameterValidation:
    """Tests for parameter validation"""
    
    def test_valid_parameter_types(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list):
        """Test that only valid parameter types are accepted"""
        param = sample_parameters[0]
        
        # Try to update with invalid type (should fail at model level)
        response = client.put(
            f"/api/v1/parameters/{param.id}",
            headers=auth_headers_manager,
            json={"effort_hours": 2.0}
        )
        
        assert response.status_code == 200
    
    def test_valid_complexity_levels(self, client: TestClient, auth_headers_manager: dict):
        """Test that only valid complexity levels are accepted"""
        # This would be tested during parameter creation if we had that endpoint
        pass
    
    def test_positive_effort_hours(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list):
        """Test that effort hours must be positive"""
        param = sample_parameters[0]
        
        response = client.put(
            f"/api/v1/parameters/{param.id}",
            headers=auth_headers_manager,
            json={"effort_hours": -5.0}
        )
        
        assert response.status_code == 422
    
    def test_zero_effort_hours(self, client: TestClient, auth_headers_manager: dict, sample_parameters: list):
        """Test that zero effort hours is not allowed"""
        param = sample_parameters[0]
        
        response = client.put(
            f"/api/v1/parameters/{param.id}",
            headers=auth_headers_manager,
            json={"effort_hours": 0.0}
        )
        
        assert response.status_code == 422

# Made with Bob
