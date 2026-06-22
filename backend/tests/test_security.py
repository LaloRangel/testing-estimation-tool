"""
Unit Tests for Security Utilities
Tests for password hashing, JWT tokens, and authentication
"""

import pytest
from datetime import datetime, timedelta
from jose import jwt, JWTError

from app.utils.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
    authenticate_user,
    get_current_user,
    get_current_active_user,
    require_test_manager
)
from app.models import User
from config import settings


class TestPasswordHashing:
    """Tests for password hashing functions"""
    
    def test_password_hashing(self):
        """Test password hashing"""
        password = "TestPassword123!"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert len(hashed) > 0
        assert hashed.startswith("$2b$")  # bcrypt hash prefix
    
    def test_password_verification_success(self):
        """Test successful password verification"""
        password = "TestPassword123!"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_password_verification_failure(self):
        """Test failed password verification"""
        password = "TestPassword123!"
        wrong_password = "WrongPassword456!"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_different_hashes_for_same_password(self):
        """Test that same password produces different hashes (salt)"""
        password = "TestPassword123!"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        assert hash1 != hash2
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


class TestJWTTokens:
    """Tests for JWT token creation and decoding"""
    
    def test_create_access_token(self):
        """Test creating an access token"""
        data = {"sub": "testuser"}
        token = create_access_token(data)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_create_token_with_expiration(self):
        """Test creating a token with custom expiration"""
        data = {"sub": "testuser"}
        expires_delta = timedelta(minutes=30)
        token = create_access_token(data, expires_delta)
        
        assert token is not None
        
        # Decode and verify expiration
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        exp = datetime.fromtimestamp(payload["exp"])
        now = datetime.utcnow()
        
        # Should expire in approximately 30 minutes
        time_diff = (exp - now).total_seconds()
        assert 1700 < time_diff < 1900  # Allow some margin
    
    def test_decode_valid_token(self):
        """Test decoding a valid token"""
        data = {"sub": "testuser", "role": "tester"}
        token = create_access_token(data)
        
        decoded = decode_access_token(token)
        
        assert decoded is not None
        assert decoded["sub"] == "testuser"
        assert decoded["role"] == "tester"
        assert "exp" in decoded
    
    def test_decode_invalid_token(self):
        """Test decoding an invalid token"""
        invalid_token = "invalid.token.here"
        
        decoded = decode_access_token(invalid_token)
        
        assert decoded is None
    
    def test_decode_expired_token(self):
        """Test decoding an expired token"""
        data = {"sub": "testuser"}
        expires_delta = timedelta(seconds=-1)  # Already expired
        token = create_access_token(data, expires_delta)
        
        decoded = decode_access_token(token)
        
        assert decoded is None
    
    def test_token_contains_required_fields(self):
        """Test that token contains all required fields"""
        data = {"sub": "testuser", "role": "test_manager"}
        token = create_access_token(data)
        
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        
        assert "sub" in payload
        assert "exp" in payload
        assert "role" in payload
        assert payload["sub"] == "testuser"
        assert payload["role"] == "test_manager"


class TestAuthentication:
    """Tests for authentication functions"""
    
    def test_authenticate_user_success(self, db, test_manager_user):
        """Test successful user authentication"""
        user = authenticate_user(db, "testmanager", "TestPass123!")
        
        assert user is not None
        assert user.username == "testmanager"
        assert user.email == "testmanager@test.com"
    
    def test_authenticate_user_wrong_password(self, db, test_manager_user):
        """Test authentication with wrong password"""
        user = authenticate_user(db, "testmanager", "WrongPassword!")
        
        assert user is False
    
    def test_authenticate_user_nonexistent(self, db):
        """Test authentication with nonexistent user"""
        user = authenticate_user(db, "nonexistent", "password")
        
        assert user is False
    
    def test_authenticate_inactive_user(self, db, inactive_user):
        """Test authentication with inactive user"""
        user = authenticate_user(db, "inactive", "TestPass123!")
        
        # Should return user object but is_active will be False
        assert user is not False
        assert user.is_active is False


class TestAuthorizationDependencies:
    """Tests for authorization dependency functions"""
    
    @pytest.mark.asyncio
    async def test_get_current_user_valid_token(self, db, test_manager_user):
        """Test getting current user with valid token"""
        token = create_access_token({"sub": test_manager_user.username})
        
        user = await get_current_user(token, db)
        
        assert user is not None
        assert user.username == test_manager_user.username
        assert user.id == test_manager_user.id
    
    @pytest.mark.asyncio
    async def test_get_current_user_invalid_token(self, db):
        """Test getting current user with invalid token"""
        from fastapi import HTTPException
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user("invalid.token", db)
        
        assert exc_info.value.status_code == 401
    
    @pytest.mark.asyncio
    async def test_get_current_user_nonexistent_user(self, db):
        """Test getting current user when user doesn't exist"""
        from fastapi import HTTPException
        
        token = create_access_token({"sub": "nonexistent"})
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(token, db)
        
        assert exc_info.value.status_code == 401
    
    @pytest.mark.asyncio
    async def test_get_current_active_user_active(self, db, test_manager_user):
        """Test getting active user"""
        user = await get_current_active_user(test_manager_user)
        
        assert user is not None
        assert user.username == test_manager_user.username
        assert user.is_active is True
    
    @pytest.mark.asyncio
    async def test_get_current_active_user_inactive(self, db, inactive_user):
        """Test getting inactive user raises exception"""
        from fastapi import HTTPException
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_active_user(inactive_user)
        
        assert exc_info.value.status_code == 400
        assert "Inactive user" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_require_test_manager_authorized(self, db, test_manager_user):
        """Test test manager requirement with authorized user"""
        user = await require_test_manager(test_manager_user)
        
        assert user is not None
        assert user.role == "test_manager"
    
    @pytest.mark.asyncio
    async def test_require_test_manager_unauthorized(self, db, tester_user):
        """Test test manager requirement with unauthorized user"""
        from fastapi import HTTPException
        
        with pytest.raises(HTTPException) as exc_info:
            await require_test_manager(tester_user)
        
        assert exc_info.value.status_code == 403
        assert "Not enough permissions" in str(exc_info.value.detail)


class TestSecurityEdgeCases:
    """Tests for edge cases and security scenarios"""
    
    def test_empty_password_hash(self):
        """Test hashing empty password"""
        password = ""
        hashed = get_password_hash(password)
        
        assert hashed is not None
        assert verify_password(password, hashed) is True
    
    def test_very_long_password(self):
        """Test hashing very long password"""
        password = "a" * 1000
        hashed = get_password_hash(password)
        
        assert hashed is not None
        assert verify_password(password, hashed) is True
    
    def test_special_characters_in_password(self):
        """Test password with special characters"""
        password = "P@ssw0rd!#$%^&*()_+-=[]{}|;:',.<>?/~`"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_unicode_in_password(self):
        """Test password with unicode characters"""
        password = "Pässwörd123!你好"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_token_with_extra_claims(self):
        """Test token with additional custom claims"""
        data = {
            "sub": "testuser",
            "role": "tester",
            "custom_field": "custom_value",
            "permissions": ["read", "write"]
        }
        token = create_access_token(data)
        decoded = decode_access_token(token)
        
        assert decoded is not None
        assert decoded["custom_field"] == "custom_value"
        assert decoded["permissions"] == ["read", "write"]
    
    def test_token_without_sub_claim(self):
        """Test creating token without 'sub' claim"""
        data = {"role": "tester"}
        token = create_access_token(data)
        
        # Should still create token, but might fail validation later
        assert token is not None
        decoded = decode_access_token(token)
        assert decoded is not None
        assert "sub" not in decoded or decoded.get("sub") is None

# Made with Bob
