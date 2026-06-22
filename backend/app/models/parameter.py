"""
Parameter Models
Handles effort parameters and their history
"""
from sqlalchemy import Column, Integer, String, Numeric, Boolean, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class ParameterType(str, enum.Enum):
    """Parameter type enumeration"""
    ANALYSIS = "analysis"
    DESIGN = "design"
    EXECUTION = "execution"
    DATA = "data"


class ComplexityLevel(str, enum.Enum):
    """Complexity level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"


class Parameter(Base):
    """
    Parameter model for effort configuration
    
    Stores configurable effort hours for different activities and complexity levels.
    Only one active parameter per (type, complexity) combination.
    
    Attributes:
        parameter_id: Primary key
        parameter_type: Type of activity (analysis, design, execution, data)
        complexity_level: Complexity level (low, medium, high, very_high)
        effort_hours: Hours of effort required
        is_active: Whether this parameter is currently active
        created_at: Creation timestamp
        updated_at: Last update timestamp
        updated_by: User who last updated this parameter
    
    Relationships:
        updater: User who last updated this parameter
        history: History of changes to this parameter
    """
    __tablename__ = "parameters"
    
    # Primary Key
    parameter_id = Column(Integer, primary_key=True, index=True)
    
    # Parameter Definition
    parameter_type = Column(Enum(ParameterType), nullable=False)
    complexity_level = Column(Enum(ComplexityLevel), nullable=False)
    effort_hours = Column(Numeric(10, 2), nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Foreign Keys
    updated_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    
    # Relationships
    updater = relationship("User", foreign_keys=[updated_by])
    history = relationship("ParameterHistory", back_populates="parameter", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Parameter(id={self.parameter_id}, type='{self.parameter_type}', complexity='{self.complexity_level}', hours={self.effort_hours})>"


class ParameterHistory(Base):
    """
    Parameter history model for tracking changes
    
    Records all changes made to parameters for audit and traceability.
    
    Attributes:
        history_id: Primary key
        parameter_id: Reference to the parameter
        parameter_type: Type at time of change
        complexity_level: Complexity at time of change
        old_value: Previous effort hours value
        new_value: New effort hours value
        changed_by: User who made the change
        changed_at: When the change was made
        change_reason: Optional reason for the change
    
    Relationships:
        parameter: The parameter this history entry belongs to
        changer: User who made the change
    """
    __tablename__ = "parameter_history"
    
    # Primary Key
    history_id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    parameter_id = Column(Integer, ForeignKey("parameters.parameter_id"), nullable=False)
    
    # Historical Data
    parameter_type = Column(Enum(ParameterType), nullable=False)
    complexity_level = Column(Enum(ComplexityLevel), nullable=False)
    old_value = Column(Numeric(10, 2), nullable=False)
    new_value = Column(Numeric(10, 2), nullable=False)
    
    # Change Tracking
    changed_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    changed_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    change_reason = Column(Text, nullable=True)
    
    # Relationships
    parameter = relationship("Parameter", back_populates="history")
    changer = relationship("User", foreign_keys=[changed_by])
    
    def __repr__(self):
        return f"<ParameterHistory(id={self.history_id}, parameter_id={self.parameter_id}, {self.old_value} -> {self.new_value})>"

# Made with Bob
