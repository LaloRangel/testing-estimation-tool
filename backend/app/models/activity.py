"""
Activity Models
Handles additional activities and their history
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class ActivityActionType(str, enum.Enum):
    """Activity action type enumeration"""
    CREATED = "created"
    UPDATED = "updated"
    DELETED = "deleted"
    ACTIVATED = "activated"
    DEACTIVATED = "deactivated"


class Activity(Base):
    """
    Activity model for additional testing activities
    
    Stores catalog of additional activities that can be included in estimations
    (e.g., Test Planning, Test Reporting, Defect Management).
    
    Attributes:
        activity_id: Primary key
        activity_name: Name of the activity (unique)
        description: Optional description of the activity
        is_active: Whether this activity is currently active
        created_at: Creation timestamp
        updated_at: Last update timestamp
        updated_by: User who last updated this activity
    
    Relationships:
        updater: User who last updated this activity
        history: History of changes to this activity
        estimation_activities: Estimations that use this activity
    """
    __tablename__ = "activities"
    
    # Primary Key
    activity_id = Column(Integer, primary_key=True, index=True)
    
    # Activity Definition
    activity_name = Column(String(200), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Foreign Keys
    updated_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    
    # Relationships
    updater = relationship("User", foreign_keys=[updated_by])
    history = relationship("ActivityHistory", back_populates="activity", cascade="all, delete-orphan")
    estimation_activities = relationship("EstimationActivity", back_populates="activity")
    
    def __repr__(self):
        return f"<Activity(id={self.activity_id}, name='{self.activity_name}', active={self.is_active})>"


class ActivityHistory(Base):
    """
    Activity history model for tracking changes
    
    Records all changes made to activities for audit and traceability.
    
    Attributes:
        history_id: Primary key
        activity_id: Reference to the activity
        action_type: Type of action performed
        old_value: Previous state (JSON string)
        new_value: New state (JSON string)
        changed_by: User who made the change
        changed_at: When the change was made
    
    Relationships:
        activity: The activity this history entry belongs to
        changer: User who made the change
    """
    __tablename__ = "activity_history"
    
    # Primary Key
    history_id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    activity_id = Column(Integer, ForeignKey("activities.activity_id"), nullable=False)
    
    # Historical Data
    action_type = Column(Enum(ActivityActionType), nullable=False)
    old_value = Column(Text, nullable=True)  # JSON string
    new_value = Column(Text, nullable=True)  # JSON string
    
    # Change Tracking
    changed_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    changed_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    activity = relationship("Activity", back_populates="history")
    changer = relationship("User", foreign_keys=[changed_by])
    
    def __repr__(self):
        return f"<ActivityHistory(id={self.history_id}, activity_id={self.activity_id}, action='{self.action_type}')>"

# Made with Bob
