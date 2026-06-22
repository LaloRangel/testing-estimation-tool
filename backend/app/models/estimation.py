"""
Estimation Models
Core models for test estimation management
"""
from sqlalchemy import Column, Integer, String, Numeric, Boolean, DateTime, Enum, ForeignKey, Text, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class EstimationStatus(str, enum.Enum):
    """Estimation status enumeration"""
    ACTIVE = "active"
    ARCHIVED = "archived"


class Estimation(Base):
    """
    Main estimation model
    
    Stores the complete test estimation with all calculated values.
    Each estimation has a unique folio and preserves a snapshot of parameters used.
    
    Attributes:
        estimation_id: Primary key
        folio: Unique estimation identifier (e.g., EST-2024-001)
        client_name: Name of the client
        project_name: Name of the project
        project_description: Optional project description
        estimated_start_date: Estimated project start date
        estimated_end_date: Estimated project end date
        total_test_cases: Total number of test cases
        regression_percentage: Percentage of test cases for regression
        retest_percentage: Percentage of test cases for retest
        regression_test_cases: Calculated number of regression test cases
        retest_test_cases: Calculated number of retest test cases
        uat_support_percentage: Percentage for UAT support
        total_design_hours: Total hours for test case design
        total_execution_hours: Total hours for test case execution
        total_data_hours: Total hours for test data creation
        total_regression_hours: Total hours for regression testing
        total_retest_hours: Total hours for retest
        total_activities_hours: Total hours for additional activities
        total_hours: Grand total of all hours
        weighted_avg_execution: Weighted average execution time per test case
        status: Estimation status (active/archived)
        created_by: User who created the estimation
        created_at: Creation timestamp
        updated_by: User who last updated the estimation
        updated_at: Last update timestamp
    
    Relationships:
        creator: User who created this estimation
        updater: User who last updated this estimation
        functionalities: Test case functionalities
        activities: Additional activities included
        parameters: Snapshot of parameters used
        documents: Supporting documents
    """
    __tablename__ = "estimations"
    
    # Primary Key
    estimation_id = Column(Integer, primary_key=True, index=True)
    
    # Unique Identifier
    folio = Column(String(50), unique=True, nullable=False, index=True)
    
    # Project Information
    client_name = Column(String(200), nullable=False, index=True)
    project_name = Column(String(200), nullable=False, index=True)
    project_description = Column(Text, nullable=True)
    estimated_start_date = Column(Date, nullable=True)
    estimated_end_date = Column(Date, nullable=True)
    
    # Test Case Metrics
    total_test_cases = Column(Integer, nullable=False, default=0)
    regression_percentage = Column(Numeric(5, 2), nullable=False, default=0)
    retest_percentage = Column(Numeric(5, 2), nullable=False, default=0)
    regression_test_cases = Column(Numeric(10, 2), nullable=False, default=0)
    retest_test_cases = Column(Numeric(10, 2), nullable=False, default=0)
    uat_support_percentage = Column(Numeric(5, 2), nullable=True, default=0)
    
    # Calculated Hours (stored for performance)
    total_design_hours = Column(Numeric(10, 2), nullable=False, default=0)
    total_execution_hours = Column(Numeric(10, 2), nullable=False, default=0)
    total_data_hours = Column(Numeric(10, 2), nullable=False, default=0)
    total_regression_hours = Column(Numeric(10, 2), nullable=False, default=0)
    total_retest_hours = Column(Numeric(10, 2), nullable=False, default=0)
    total_activities_hours = Column(Numeric(10, 2), nullable=False, default=0)
    total_hours = Column(Numeric(10, 2), nullable=False, default=0)
    
    # Weighted Average (critical for regression/retest calculations)
    weighted_avg_execution = Column(Numeric(10, 4), nullable=False, default=0)
    
    # Status
    status = Column(Enum(EstimationStatus), nullable=False, default=EstimationStatus.ACTIVE)
    
    # Audit Fields
    created_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    updated_by = Column(Integer, ForeignKey("users.user_id"), nullable=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    creator = relationship("User", foreign_keys=[created_by], back_populates="estimations")
    updater = relationship("User", foreign_keys=[updated_by])
    functionalities = relationship("EstimationFunctionality", back_populates="estimation", cascade="all, delete-orphan")
    activities = relationship("EstimationActivity", back_populates="estimation", cascade="all, delete-orphan")
    parameters = relationship("EstimationParameter", back_populates="estimation", cascade="all, delete-orphan")
    documents = relationship("EstimationDocument", back_populates="estimation", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Estimation(id={self.estimation_id}, folio='{self.folio}', client='{self.client_name}', total_hours={self.total_hours})>"


class EstimationFunctionality(Base):
    """
    Estimation functionality model
    
    Stores test case distribution by functionality and complexity level.
    Each functionality belongs to one estimation.
    
    Attributes:
        functionality_id: Primary key
        estimation_id: Reference to parent estimation
        functionality_name: Name of the functionality
        tc_low_complexity: Number of low complexity test cases
        tc_medium_complexity: Number of medium complexity test cases
        tc_high_complexity: Number of high complexity test cases
        tc_very_high_complexity: Number of very high complexity test cases
        total_test_cases: Total test cases for this functionality
        design_hours_*: Calculated design hours per complexity
        execution_hours_*: Calculated execution hours per complexity
        data_hours_*: Calculated data creation hours per complexity
    
    Relationships:
        estimation: Parent estimation
    """
    __tablename__ = "estimation_functionalities"
    
    # Primary Key
    functionality_id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Key
    estimation_id = Column(Integer, ForeignKey("estimations.estimation_id"), nullable=False, index=True)
    
    # Functionality Information
    functionality_name = Column(String(200), nullable=False)
    
    # Test Case Distribution by Complexity
    tc_low_complexity = Column(Integer, nullable=False, default=0)
    tc_medium_complexity = Column(Integer, nullable=False, default=0)
    tc_high_complexity = Column(Integer, nullable=False, default=0)
    tc_very_high_complexity = Column(Integer, nullable=False, default=0)
    total_test_cases = Column(Integer, nullable=False, default=0)
    
    # Calculated Design Hours
    design_hours_low = Column(Numeric(10, 2), nullable=False, default=0)
    design_hours_medium = Column(Numeric(10, 2), nullable=False, default=0)
    design_hours_high = Column(Numeric(10, 2), nullable=False, default=0)
    design_hours_very_high = Column(Numeric(10, 2), nullable=False, default=0)
    
    # Calculated Execution Hours
    execution_hours_low = Column(Numeric(10, 2), nullable=False, default=0)
    execution_hours_medium = Column(Numeric(10, 2), nullable=False, default=0)
    execution_hours_high = Column(Numeric(10, 2), nullable=False, default=0)
    execution_hours_very_high = Column(Numeric(10, 2), nullable=False, default=0)
    
    # Calculated Data Creation Hours
    data_hours_low = Column(Numeric(10, 2), nullable=False, default=0)
    data_hours_medium = Column(Numeric(10, 2), nullable=False, default=0)
    data_hours_high = Column(Numeric(10, 2), nullable=False, default=0)
    data_hours_very_high = Column(Numeric(10, 2), nullable=False, default=0)
    
    # Relationship
    estimation = relationship("Estimation", back_populates="functionalities")
    
    def __repr__(self):
        return f"<EstimationFunctionality(id={self.functionality_id}, name='{self.functionality_name}', total_tc={self.total_test_cases})>"


class EstimationActivity(Base):
    """
    Estimation activity model
    
    Stores additional activities included in an estimation.
    Links estimations to activities with estimated effort.
    
    Attributes:
        estimation_activity_id: Primary key
        estimation_id: Reference to parent estimation
        activity_id: Reference to activity catalog
        activity_name: Snapshot of activity name
        estimated_minutes: Estimated minutes for this activity
        estimated_hours: Calculated hours (minutes / 60)
    
    Relationships:
        estimation: Parent estimation
        activity: Activity from catalog
    """
    __tablename__ = "estimation_activities"
    
    # Primary Key
    estimation_activity_id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    estimation_id = Column(Integer, ForeignKey("estimations.estimation_id"), nullable=False, index=True)
    activity_id = Column(Integer, ForeignKey("activities.activity_id"), nullable=False)
    
    # Activity Snapshot (preserved even if activity is later modified)
    activity_name = Column(String(200), nullable=False)
    
    # Effort Estimation
    estimated_minutes = Column(Integer, nullable=False, default=0)
    estimated_hours = Column(Numeric(10, 2), nullable=False, default=0)
    
    # Relationships
    estimation = relationship("Estimation", back_populates="activities")
    activity = relationship("Activity", back_populates="estimation_activities")
    
    def __repr__(self):
        return f"<EstimationActivity(id={self.estimation_activity_id}, activity='{self.activity_name}', hours={self.estimated_hours})>"


class EstimationParameter(Base):
    """
    Estimation parameter snapshot model
    
    Stores a snapshot of all parameters used in an estimation.
    This ensures historical accuracy even if parameters change later.
    
    Attributes:
        snapshot_id: Primary key
        estimation_id: Reference to parent estimation
        parameter_type: Type of parameter
        complexity_level: Complexity level
        effort_hours: Hours value at time of estimation
        snapshot_date: When this snapshot was taken
    
    Relationships:
        estimation: Parent estimation
    """
    __tablename__ = "estimation_parameters"
    
    # Primary Key
    snapshot_id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Key
    estimation_id = Column(Integer, ForeignKey("estimations.estimation_id"), nullable=False, index=True)
    
    # Parameter Snapshot
    parameter_type = Column(String(50), nullable=False)
    complexity_level = Column(String(50), nullable=False)
    effort_hours = Column(Numeric(10, 2), nullable=False)
    snapshot_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationship
    estimation = relationship("Estimation", back_populates="parameters")
    
    def __repr__(self):
        return f"<EstimationParameter(id={self.snapshot_id}, type='{self.parameter_type}', complexity='{self.complexity_level}', hours={self.effort_hours})>"


class EstimationDocument(Base):
    """
    Estimation document model
    
    Stores references to documents attached to estimations.
    
    Attributes:
        document_id: Primary key
        estimation_id: Reference to parent estimation
        file_name: Original filename
        file_path: Path to stored file
        file_type: MIME type or extension
        file_size: Size in bytes
        uploaded_by: User who uploaded the document
        uploaded_at: Upload timestamp
    
    Relationships:
        estimation: Parent estimation
        uploader: User who uploaded the document
    """
    __tablename__ = "estimation_documents"
    
    # Primary Key
    document_id = Column(Integer, primary_key=True, index=True)
    
    # Foreign Keys
    estimation_id = Column(Integer, ForeignKey("estimations.estimation_id"), nullable=False, index=True)
    
    # File Information
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(100), nullable=False)
    file_size = Column(Integer, nullable=False)  # Size in bytes
    
    # Audit
    uploaded_by = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    estimation = relationship("Estimation", back_populates="documents")
    uploader = relationship("User", foreign_keys=[uploaded_by])
    
    def __repr__(self):
        return f"<EstimationDocument(id={self.document_id}, filename='{self.file_name}', size={self.file_size})>"

# Made with Bob
