"""
Audit Log Model
Tracks all user actions for security and compliance
"""
from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class ActionType(str, enum.Enum):
    """Action type enumeration"""
    LOGIN = "login"
    LOGOUT = "logout"
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    EXPORT = "export"
    VIEW = "view"


class EntityType(str, enum.Enum):
    """Entity type enumeration"""
    ESTIMATION = "estimation"
    PARAMETER = "parameter"
    ACTIVITY = "activity"
    REPORT = "report"
    USER = "user"
    DOCUMENT = "document"


class AuditLog(Base):
    """
    Audit log model for tracking all user actions
    
    Records every significant action in the system for security,
    compliance, and troubleshooting purposes.
    
    Attributes:
        log_id: Primary key
        user_id: User who performed the action
        action_type: Type of action performed
        entity_type: Type of entity affected
        entity_id: ID of the affected entity
        details: Additional details in JSON format
        ip_address: IP address of the user
        timestamp: When the action occurred
    
    Relationships:
        user: User who performed the action
    """
    __tablename__ = "audit_log"
    
    # Primary Key
    log_id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Key
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    
    # Action Information
    action_type = Column(Enum(ActionType), nullable=False, index=True)
    entity_type = Column(Enum(EntityType), nullable=False, index=True)
    entity_id = Column(Integer, nullable=True)  # Nullable for actions like login
    
    # Additional Details
    details = Column(JSON, nullable=True)  # Store additional context as JSON
    ip_address = Column(String(45), nullable=True)  # IPv4 or IPv6
    
    # Timestamp
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    
    # Relationship
    user = relationship("User", back_populates="audit_logs")
    
    def __repr__(self):
        return f"<AuditLog(id={self.log_id}, user_id={self.user_id}, action='{self.action_type}', entity='{self.entity_type}')>"

# Made with Bob
