"""
API Tests for Authentication Endpoints
Tests for login, logout, token refresh, and user info endpoints
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import User, AuditLog


class TestAuthenticationEndpoints:
    """Tests for authentication API endpoints"""
    
    def test_login_success(self, client: TestClient, test_manager_user: User):
        """Test successful login"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "testmanager",
                "password": "TestPass123!"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
        assert data["user"]["username"] == "testmanager"
        assert data["user"]["role"] == "test_manager"
    
    def test_login_wrong_password(self, client: TestClient, test_manager_user: User):
        """Test login with wrong password"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "testmanager",
                "password": "WrongPassword!"
            }
        )
        
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]
    
    def test_login_nonexistent_user(self, client: TestClient):
        """Test login with nonexistent user"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "nonexistent",
                "password": "password"
            }
        )
        
        assert response.status_code == 401
        assert "Incorrect username or password" in response.json()["detail"]
    
    def test_login_inactive_user(self, client: TestClient, inactive_user: User):
        """Test login with inactive user"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "inactive",
                "password": "TestPass123!"
            }
        )
        
        assert response.status_code == 400
        assert "Inactive user" in response.json()["detail"]
    
    def test_login_missing_username(self, client: TestClient):
        """Test login without username"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "password": "password"
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_login_missing_password(self, client: TestClient):
        """Test login without password"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "testuser"
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_login_creates_audit_log(self, client: TestClient, test_manager_user: User, db: Session):
        """Test that login creates an audit log entry"""
        response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "testmanager",
                "password": "TestPass123!"
            }
        )
        
        assert response.status_code == 200
        
        # Check audit log
        audit_log = db.query(AuditLog).filter(
            AuditLog.action == "login",
            AuditLog.user_id == test_manager_user.id
        ).first()
        
        assert audit_log is not None
        assert audit_log.entity_type == "user"


class TestGetCurrentUser:
    """Tests for getting current user info"""
    
    def test_get_current_user_success(self, client: TestClient, auth_headers_manager: dict):
        """Test getting current user info with valid token"""
        response = client.get(
            "/api/v1/auth/me",
            headers=auth_headers_manager
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "testmanager"
        assert data["email"] == "testmanager@test.com"
        assert data["role"] == "test_manager"
        assert data["is_active"] is True
    
    def test_get_current_user_no_token(self, client: TestClient):
        """Test getting current user without token"""
        response = client.get("/api/v1/auth/me")
        
        assert response.status_code == 401
        assert "Not authenticated" in response.json()["detail"]
    
    def test_get_current_user_invalid_token(self, client: TestClient):
        """Test getting current user with invalid token"""
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid.token.here"}
        )
        
        assert response.status_code == 401
    
    def test_get_current_user_tester(self, client: TestClient, auth_headers_tester: dict):
        """Test getting current user info for tester"""
        response = client.get(
            "/api/v1/auth/me",
            headers=auth_headers_tester
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "tester"
        assert data["role"] == "tester"


class TestLogout:
    """Tests for logout endpoint"""
    
    def test_logout_success(self, client: TestClient, auth_headers_manager: dict, db: Session, test_manager_user: User):
        """Test successful logout"""
        response = client.post(
            "/api/v1/auth/logout",
            headers=auth_headers_manager
        )
        
        assert response.status_code == 200
        assert response.json()["message"] == "Successfully logged out"
        
        # Check audit log
        audit_log = db.query(AuditLog).filter(
            AuditLog.action == "logout",
            AuditLog.user_id == test_manager_user.id
        ).first()
        
        assert audit_log is not None
    
    def test_logout_no_token(self, client: TestClient):
        """Test logout without token"""
        response = client.post("/api/v1/auth/logout")
        
        assert response.status_code == 401


class TestTokenRefresh:
    """Tests for token refresh endpoint"""
    
    def test_refresh_token_success(self, client: TestClient, auth_headers_manager: dict):
        """Test successful token refresh"""
        response = client.post(
            "/api/v1/auth/refresh",
            headers=auth_headers_manager
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"
    
    def test_refresh_token_no_auth(self, client: TestClient):
        """Test token refresh without authentication"""
        response = client.post("/api/v1/auth/refresh")
        
        assert response.status_code == 401
    
    def test_refresh_token_invalid(self, client: TestClient):
        """Test token refresh with invalid token"""
        response = client.post(
            "/api/v1/auth/refresh",
            headers={"Authorization": "Bearer invalid.token"}
        )
        
        assert response.status_code == 401


class TestAuthenticationFlow:
    """Integration tests for complete authentication flow"""
    
    def test_complete_auth_flow(self, client: TestClient, test_manager_user: User):
        """Test complete authentication flow: login -> get user -> refresh -> logout"""
        
        # 1. Login
        login_response = client.post(
            "/api/v1/auth/login",
            json={
                "username": "testmanager",
                "password": "TestPass123!"
            }
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. Get current user
        me_response = client.get("/api/v1/auth/me", headers=headers)
        assert me_response.status_code == 200
        assert me_response.json()["username"] == "testmanager"
        
        # 3. Refresh token
        refresh_response = client.post("/api/v1/auth/refresh", headers=headers)
        assert refresh_response.status_code == 200
        new_token = refresh_response.json()["access_token"]
        assert new_token != token  # Should be a new token
        
        # 4. Use new token
        new_headers = {"Authorization": f"Bearer {new_token}"}
        me_response2 = client.get("/api/v1/auth/me", headers=new_headers)
        assert me_response2.status_code == 200
        
        # 5. Logout
        logout_response = client.post("/api/v1/auth/logout", headers=new_headers)
        assert logout_response.status_code == 200
    
    def test_multiple_concurrent_sessions(self, client: TestClient, test_manager_user: User):
        """Test that user can have multiple active sessions"""
        
        # Login twice to get two different tokens
        response1 = client.post(
            "/api/v1/auth/login",
            json={"username": "testmanager", "password": "TestPass123!"}
        )
        token1 = response1.json()["access_token"]
        
        response2 = client.post(
            "/api/v1/auth/login",
            json={"username": "testmanager", "password": "TestPass123!"}
        )
        token2 = response2.json()["access_token"]
        
        # Both tokens should work
        headers1 = {"Authorization": f"Bearer {token1}"}
        headers2 = {"Authorization": f"Bearer {token2}"}
        
        me1 = client.get("/api/v1/auth/me", headers=headers1)
        me2 = client.get("/api/v1/auth/me", headers=headers2)
        
        assert me1.status_code == 200
        assert me2.status_code == 200
        assert me1.json()["username"] == me2.json()["username"]

# Made with Bob
