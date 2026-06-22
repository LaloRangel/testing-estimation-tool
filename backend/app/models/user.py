"""
User Model
Handles user authentication and authorization
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class UserRole(str, enum.Enum):
    """User role enumeration"""
    TEST_MANAGER = "test_manager"
    TESTER = "tester"


class User(Base):
    """
    User model for authentication and authorization
    
    Attributes:
        user_id: Primary key
        username: Unique username for login
        password_hash: Hashed password (never store plain text!)
        full_name: User's full name
        email: User's email address
        role: User role (test_manager or tester)
        is_active: Whether user account is active
        created_at: Account creation timestamp
        last_login: Last successful login timestamp
    
    Relationships:
        estimations: Estimations created by this user
        parameter_updates: Parameters updated by this user
        activity_updates: Activities updated by this user
        audit_logs: Audit log entries for this user
    """
    __tablename__ = "users"
    
    # Primary Key
    user_id = Column(Integer, primary_key=True, index=True)
    
    # Authentication
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    # User Information
    full_name = Column(String(200), nullable=False)
    email = Column(String(200), nullable=False)
    
    # Authorization
    role = Column(Enum(UserRole), nullable=False, default=UserRole.TESTER)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    estimations = relationship("Estimation", back_populates="creator", foreign_keys="Estimation.created_by")
    audit_logs = relationship("AuditLog", back_populates="user")
    
    def __repr__(self):
        return f"<User(id={self.user_id}, username='{self.username}', role='{self.role}')>"
    
    def is_test_manager(self) -> bool:
        """Check if user has Test Manager role"""
        return self.role == UserRole.TEST_MANAGER
    
    def is_tester(self) -> bool:
        """Check if user has Tester role"""
        return self.role == UserRole.TESTER
    
    def can_configure_parameters(self) -> bool:
        """Check if user can configure parameters (Test Manager only)"""
        return self.is_test_manager()
    
    def can_manage_activities(self) -> bool:
        """Check if user can manage activities (Test Manager only)"""
        return self.is_test_manager()
    
    def can_view_advanced_reports(self) -> bool:
        """Check if user can view advanced reports (Test Manager only)"""
        return self.is_test_manager()

# Made with Bob
