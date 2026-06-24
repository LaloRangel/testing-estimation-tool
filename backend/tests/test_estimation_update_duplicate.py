"""
Tests for Estimation Update and Duplicate Endpoints
Tests CU-022 (Edit Estimation) and CU-023 (Duplicate Estimation)
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from decimal import Decimal

from app.models.estimation import Estimation, EstimationStatus, EstimationFunctionality, EstimationActivity
from app.models.parameter import Parameter
from app.models.activity import Activity
from app.models.user import User


class TestEstimationUpdate:
    """Test suite for estimation update endpoint (CU-022)"""
    
    def test_update_estimation_success(
        self,
        client: TestClient,
        db_session: Session,
        test_user: User,
        auth_headers: dict,
        sample_parameters: list[Parameter],
        sample_activities: list[Activity]
    ):
        """Test successful estimation update with recalculation"""
        # Create initial estimation
        estimation = Estimation(
            folio="EST-2024-0001",
            client_name="Original Client",
            project_name="Original Project",
            description="Original description",
            total_test_cases=30,
            regression_percentage=Decimal("20.0"),
            retest_percentage=Decimal("10.0"),
            uat_support_percentage=Decimal("5.0"),
            total_design_hours=Decimal("60.0"),
            total_execution_hours=Decimal("30.0"),
            total_data_hours=Decimal("15.0"),
            total_regression_hours=Decimal("6.0"),
            total_retest_hours=Decimal("3.0"),
            total_uat_support_hours=Decimal("1.5"),
            total_activities_hours=Decimal("5.0"),
            total_hours=Decimal("120.5"),
            created_by=test_user.id,
            status=EstimationStatus.ACTIVE
        )
        db_session.add(estimation)
        db_session.flush()
        
        # Add functionality
        functionality = EstimationFunctionality(
            estimation_id=estimation.id,
            name="Original Functionality",
            test_cases_low=10,
            test_cases_medium=10,
            test_cases_high=5,
            test_cases_very_high=5
        )
        db_session.add(functionality)
        
        # Add activity
        activity = EstimationActivity(
            estimation_id=estimation.id,
            activity_id=sample_activities[0].id,
            minutes=300
        )
        db_session.add(activity)
        db_session.commit()
        
        # Update data
        update_data = {
            "client_name": "Updated Client",
            "project_name": "Updated Project",
            "description": "Updated description",
            "regression_percentage": 25.0,
            "retest_percentage": 15.0,
            "uat_support_percentage": 10.0,
            "functionalities": [
                {
                    "name": "Updated Functionality",
                    "test_cases_low": 15,
                    "test_cases_medium": 10,
                    "test_cases_high": 5,
                    "test_cases_very_high": 0
                }
            ],
            "test_data": {
                "data_low": 5,
                "data_medium": 3,
                "data_high": 2,
                "data_very_high": 0
            },
            "activities": [
                {
                    "activity_id": sample_activities[0].id,
                    "minutes": 240
                }
            ]
        }
        
        # Execute update
        response = client.put(
            f"/api/v1/estimations/{estimation.id}",
            json=update_data,
            headers=auth_headers
        )
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        
        # Verify updated fields
        assert data["client_name"] == "Updated Client"
        assert data["project_name"] == "Updated Project"
        assert data["description"] == "Updated description"
        assert float(data["regression_percentage"]) == 25.0
        assert float(data["retest_percentage"]) == 15.0
        
        # Verify folio remains the same
        assert data["folio"] == "EST-2024-0001"
        
        # Verify recalculation occurred
        assert data["total_test_cases"] == 30  # 15+10+5+0
        assert float(data["total_hours"]) > 0
        
        # Verify functionalities were updated
        assert len(data["functionalities"]) == 1
        assert data["functionalities"][0]["name"] == "Updated Functionality"
        
        # Verify activities were updated
        assert len(data["activities"]) == 1
        assert data["activities"][0]["minutes"] == 240
    
    def test_update_estimation_not_found(
        self,
        client: TestClient,
        auth_headers: dict
    ):
        """Test update of non-existent estimation"""
        update_data = {
            "client_name": "Test Client",
            "project_name": "Test Project",
            "regression_percentage": 20.0,
            "retest_percentage": 10.0,
            "functionalities": [
                {
                    "name": "Test Functionality",
                    "test_cases_low": 10,
                    "test_cases_medium": 5,
                    "test_cases_high": 3,
                    "test_cases_very_high": 2
                }
            ]
        }
        
        response = client.put(
            "/api/v1/estimations/99999",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_update_archived_estimation_fails(
        self,
        client: TestClient,
        db_session: Session,
        test_user: User,
        auth_headers: dict
    ):
        """Test that archived estimations cannot be updated (RN-022-2)"""
        # Create archived estimation
        estimation = Estimation(
            folio="EST-2024-0002",
            client_name="Test Client",
            project_name="Test Project",
            total_test_cases=20,
            regression_percentage=Decimal("20.0"),
            retest_percentage=Decimal("10.0"),
            uat_support_percentage=Decimal("0.0"),
            total_design_hours=Decimal("40.0"),
            total_execution_hours=Decimal("20.0"),
            total_data_hours=Decimal("10.0"),
            total_regression_hours=Decimal("4.0"),
            total_retest_hours=Decimal("2.0"),
            total_uat_support_hours=Decimal("0.0"),
            total_activities_hours=Decimal("0.0"),
            total_hours=Decimal("76.0"),
            created_by=test_user.id,
            status=EstimationStatus.ARCHIVED  # Archived status
        )
        db_session.add(estimation)
        db_session.commit()
        
        update_data = {
            "client_name": "Updated Client",
            "project_name": "Updated Project",
            "regression_percentage": 25.0,
            "retest_percentage": 15.0,
            "functionalities": [
                {
                    "name": "Test Functionality",
                    "test_cases_low": 10,
                    "test_cases_medium": 5,
                    "test_cases_high": 3,
                    "test_cases_very_high": 2
                }
            ]
        }
        
        response = client.put(
            f"/api/v1/estimations/{estimation.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "ACTIVE" in response.json()["detail"]
    
    def test_update_uses_current_parameters(
        self,
        client: TestClient,
        db_session: Session,
        test_user: User,
        auth_headers: dict,
        sample_parameters: list[Parameter],
        sample_activities: list[Activity]
    ):
        """Test that update uses CURRENT parameters, not original (RN-008)"""
        # Create estimation with original parameters
        estimation = Estimation(
            folio="EST-2024-0003",
            client_name="Test Client",
            project_name="Test Project",
            total_test_cases=20,
            regression_percentage=Decimal("20.0"),
            retest_percentage=Decimal("10.0"),
            uat_support_percentage=Decimal("0.0"),
            total_design_hours=Decimal("40.0"),
            total_execution_hours=Decimal("20.0"),
            total_data_hours=Decimal("10.0"),
            total_regression_hours=Decimal("4.0"),
            total_retest_hours=Decimal("2.0"),
            total_uat_support_hours=Decimal("0.0"),
            total_activities_hours=Decimal("0.0"),
            total_hours=Decimal("76.0"),
            created_by=test_user.id,
            status=EstimationStatus.ACTIVE
        )
        db_session.add(estimation)
        db_session.flush()
        
        functionality = EstimationFunctionality(
            estimation_id=estimation.id,
            name="Test Functionality",
            test_cases_low=10,
            test_cases_medium=5,
            test_cases_high=3,
            test_cases_very_high=2
        )
        db_session.add(functionality)
        db_session.commit()
        
        # Modify parameters (simulate parameter change)
        for param in sample_parameters:
            if param.parameter_type == "test_case_design" and param.complexity == "low":
                param.effort_hours = Decimal("3.0")  # Changed from 2.0
        db_session.commit()
        
        # Update estimation
        update_data = {
            "client_name": "Test Client",
            "project_name": "Test Project",
            "regression_percentage": 20.0,
            "retest_percentage": 10.0,
            "functionalities": [
                {
                    "name": "Test Functionality",
                    "test_cases_low": 10,
                    "test_cases_medium": 5,
                    "test_cases_high": 3,
                    "test_cases_very_high": 2
                }
            ]
        }
        
        response = client.put(
            f"/api/v1/estimations/{estimation.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify recalculation with new parameters
        # Design hours should reflect the new parameter (3.0 instead of 2.0 for low)
        # 10*3.0 + 5*4.0 + 3*8.0 + 2*16.0 = 30 + 20 + 24 + 32 = 106
        assert float(data["total_design_hours"]) == 106.0


class TestEstimationDuplicate:
    """Test suite for estimation duplicate endpoint (CU-023)"""
    
    def test_duplicate_estimation_success(
        self,
        client: TestClient,
        db_session: Session,
        test_user: User,
        auth_headers: dict,
        sample_parameters: list[Parameter],
        sample_activities: list[Activity]
    ):
        """Test successful estimation duplication"""
        # Create original estimation
        estimation = Estimation(
            folio="EST-2024-0010",
            client_name="Original Client",
            project_name="Original Project",
            description="Original description",
            total_test_cases=30,
            regression_percentage=Decimal("20.0"),
            retest_percentage=Decimal("10.0"),
            uat_support_percentage=Decimal("5.0"),
            total_design_hours=Decimal("60.0"),
            total_execution_hours=Decimal("30.0"),
            total_data_hours=Decimal("15.0"),
            total_regression_hours=Decimal("6.0"),
            total_retest_hours=Decimal("3.0"),
            total_uat_support_hours=Decimal("1.5"),
            total_activities_hours=Decimal("5.0"),
            total_hours=Decimal("120.5"),
            created_by=test_user.id,
            status=EstimationStatus.ACTIVE
        )
        db_session.add(estimation)
        db_session.flush()
        
        # Add functionality
        functionality = EstimationFunctionality(
            estimation_id=estimation.id,
            name="Original Functionality",
            test_cases_low=10,
            test_cases_medium=10,
            test_cases_high=5,
            test_cases_very_high=5
        )
        db_session.add(functionality)
        
        # Add activity
        activity = EstimationActivity(
            estimation_id=estimation.id,
            activity_id=sample_activities[0].id,
            minutes=300
        )
        db_session.add(activity)
        db_session.commit()
        
        # Duplicate estimation
        response = client.post(
            f"/api/v1/estimations/{estimation.id}/duplicate",
            headers=auth_headers
        )
        
        # Assertions
        assert response.status_code == 201
        data = response.json()
        
        # Verify new folio was generated
        assert data["folio"] != "EST-2024-0010"
        assert data["folio"].startswith("EST-2024-")
        
        # Verify copied data
        assert data["client_name"] == "Original Client"
        assert data["project_name"] == "Original Project (Copy)"
        assert data["description"] == "Original description"
        assert float(data["regression_percentage"]) == 20.0
        assert float(data["retest_percentage"]) == 10.0
        
        # Verify functionalities were copied
        assert len(data["functionalities"]) == 1
        assert data["functionalities"][0]["name"] == "Original Functionality"
        assert data["functionalities"][0]["test_cases_low"] == 10
        
        # Verify activities were copied
        assert len(data["activities"]) == 1
        assert data["activities"][0]["minutes"] == 300
        
        # Verify recalculation occurred
        assert float(data["total_hours"]) > 0
        
        # Verify it's a new record
        assert data["id"] != estimation.id
    
    def test_duplicate_estimation_not_found(
        self,
        client: TestClient,
        auth_headers: dict
    ):
        """Test duplication of non-existent estimation"""
        response = client.post(
            "/api/v1/estimations/99999/duplicate",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_duplicate_is_independent(
        self,
        client: TestClient,
        db_session: Session,
        test_user: User,
        auth_headers: dict,
        sample_parameters: list[Parameter],
        sample_activities: list[Activity]
    ):
        """Test that duplicated estimation is completely independent (RN-023)"""
        # Create original estimation
        estimation = Estimation(
            folio="EST-2024-0020",
            client_name="Test Client",
            project_name="Test Project",
            total_test_cases=20,
            regression_percentage=Decimal("20.0"),
            retest_percentage=Decimal("10.0"),
            uat_support_percentage=Decimal("0.0"),
            total_design_hours=Decimal("40.0"),
            total_execution_hours=Decimal("20.0"),
            total_data_hours=Decimal("10.0"),
            total_regression_hours=Decimal("4.0"),
            total_retest_hours=Decimal("2.0"),
            total_uat_support_hours=Decimal("0.0"),
            total_activities_hours=Decimal("0.0"),
            total_hours=Decimal("76.0"),
            created_by=test_user.id,
            status=EstimationStatus.ACTIVE
        )
        db_session.add(estimation)
        db_session.flush()
        
        functionality = EstimationFunctionality(
            estimation_id=estimation.id,
            name="Test Functionality",
            test_cases_low=10,
            test_cases_medium=5,
            test_cases_high=3,
            test_cases_very_high=2
        )
        db_session.add(functionality)
        db_session.commit()
        
        original_id = estimation.id
        
        # Duplicate
        response = client.post(
            f"/api/v1/estimations/{original_id}/duplicate",
            headers=auth_headers
        )
        
        assert response.status_code == 201
        duplicate_data = response.json()
        duplicate_id = duplicate_data["id"]
        
        # Verify they are different records
        assert duplicate_id != original_id
        
        # Archive original
        estimation.status = EstimationStatus.ARCHIVED
        db_session.commit()
        
        # Verify duplicate is still ACTIVE (independent)
        duplicate = db_session.query(Estimation).filter(Estimation.id == duplicate_id).first()
        assert duplicate.status == EstimationStatus.ACTIVE
    
    def test_duplicate_uses_current_parameters(
        self,
        client: TestClient,
        db_session: Session,
        test_user: User,
        auth_headers: dict,
        sample_parameters: list[Parameter],
        sample_activities: list[Activity]
    ):
        """Test that duplicate uses CURRENT parameters for recalculation"""
        # Create original estimation
        estimation = Estimation(
            folio="EST-2024-0030",
            client_name="Test Client",
            project_name="Test Project",
            total_test_cases=20,
            regression_percentage=Decimal("20.0"),
            retest_percentage=Decimal("10.0"),
            uat_support_percentage=Decimal("0.0"),
            total_design_hours=Decimal("40.0"),
            total_execution_hours=Decimal("20.0"),
            total_data_hours=Decimal("10.0"),
            total_regression_hours=Decimal("4.0"),
            total_retest_hours=Decimal("2.0"),
            total_uat_support_hours=Decimal("0.0"),
            total_activities_hours=Decimal("0.0"),
            total_hours=Decimal("76.0"),
            created_by=test_user.id,
            status=EstimationStatus.ACTIVE
        )
        db_session.add(estimation)
        db_session.flush()
        
        functionality = EstimationFunctionality(
            estimation_id=estimation.id,
            name="Test Functionality",
            test_cases_low=10,
            test_cases_medium=5,
            test_cases_high=3,
            test_cases_very_high=2
        )
        db_session.add(functionality)
        db_session.commit()
        
        # Change parameters
        for param in sample_parameters:
            if param.parameter_type == "test_case_design" and param.complexity == "low":
                param.effort_hours = Decimal("5.0")  # Changed from 2.0
        db_session.commit()
        
        # Duplicate
        response = client.post(
            f"/api/v1/estimations/{estimation.id}/duplicate",
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        
        # Verify recalculation with new parameters
        # Design hours should reflect new parameter (5.0 instead of 2.0 for low)
        # 10*5.0 + 5*4.0 + 3*8.0 + 2*16.0 = 50 + 20 + 24 + 32 = 126
        assert float(data["total_design_hours"]) == 126.0


# Made with Bob