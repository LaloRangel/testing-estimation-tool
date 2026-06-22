"""
Seed Data Script
Populates the database with initial data for testing and development.

Usage:
    python -m scripts.seed_data
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from datetime import datetime
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import Base, User, Parameter, Activity, AuditLog
from app.utils.security import get_password_hash
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_tables():
    """Create all database tables"""
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables created successfully")


def seed_users(db: Session):
    """Create initial users"""
    logger.info("Seeding users...")
    
    users_data = [
        {
            "username": "admin",
            "email": "admin@testestimation.com",
            "full_name": "System Administrator",
            "password": "Admin123!",
            "role": "test_manager",
            "is_active": True
        },
        {
            "username": "testmanager1",
            "email": "manager1@testestimation.com",
            "full_name": "John Manager",
            "password": "Manager123!",
            "role": "test_manager",
            "is_active": True
        },
        {
            "username": "tester1",
            "email": "tester1@testestimation.com",
            "full_name": "Jane Tester",
            "password": "Tester123!",
            "role": "tester",
            "is_active": True
        },
        {
            "username": "tester2",
            "email": "tester2@testestimation.com",
            "full_name": "Bob Tester",
            "password": "Tester123!",
            "role": "tester",
            "is_active": True
        }
    ]
    
    created_users = []
    for user_data in users_data:
        # Check if user already exists
        existing_user = db.query(User).filter(User.username == user_data["username"]).first()
        if existing_user:
            logger.info(f"  ⚠️  User '{user_data['username']}' already exists, skipping...")
            created_users.append(existing_user)
            continue
        
        # Create new user
        user = User(
            username=user_data["username"],
            email=user_data["email"],
            full_name=user_data["full_name"],
            hashed_password=get_password_hash(user_data["password"]),
            role=user_data["role"],
            is_active=user_data["is_active"]
        )
        db.add(user)
        db.flush()  # Get the ID without committing
        created_users.append(user)
        logger.info(f"  ✅ Created user: {user_data['username']} ({user_data['role']})")
    
    db.commit()
    logger.info(f"✅ Users seeded successfully ({len(created_users)} users)")
    return created_users


def seed_parameters(db: Session, admin_user: User):
    """Create initial effort parameters"""
    logger.info("Seeding effort parameters...")
    
    # Check if parameters already exist
    existing_params = db.query(Parameter).first()
    if existing_params:
        logger.info("  ⚠️  Parameters already exist, skipping...")
        return
    
    # Default parameter values (in hours)
    parameters_data = [
        # Requirements Analysis Parameters
        {"parameter_type": "requirements_analysis", "complexity": "low", "effort_hours": 1.0},
        {"parameter_type": "requirements_analysis", "complexity": "medium", "effort_hours": 2.0},
        {"parameter_type": "requirements_analysis", "complexity": "high", "effort_hours": 4.0},
        {"parameter_type": "requirements_analysis", "complexity": "very_high", "effort_hours": 8.0},
        
        # Test Case Design Parameters
        {"parameter_type": "test_case_design", "complexity": "low", "effort_hours": 0.5},
        {"parameter_type": "test_case_design", "complexity": "medium", "effort_hours": 1.0},
        {"parameter_type": "test_case_design", "complexity": "high", "effort_hours": 2.0},
        {"parameter_type": "test_case_design", "complexity": "very_high", "effort_hours": 4.0},
        
        # Test Case Execution Parameters
        {"parameter_type": "test_case_execution", "complexity": "low", "effort_hours": 0.25},
        {"parameter_type": "test_case_execution", "complexity": "medium", "effort_hours": 0.5},
        {"parameter_type": "test_case_execution", "complexity": "high", "effort_hours": 1.0},
        {"parameter_type": "test_case_execution", "complexity": "very_high", "effort_hours": 2.0},
        
        # Test Data Creation Parameters
        {"parameter_type": "test_data_creation", "complexity": "low", "effort_hours": 0.5},
        {"parameter_type": "test_data_creation", "complexity": "medium", "effort_hours": 1.0},
        {"parameter_type": "test_data_creation", "complexity": "high", "effort_hours": 2.0},
        {"parameter_type": "test_data_creation", "complexity": "very_high", "effort_hours": 4.0},
    ]
    
    for param_data in parameters_data:
        parameter = Parameter(
            parameter_type=param_data["parameter_type"],
            complexity=param_data["complexity"],
            effort_hours=param_data["effort_hours"],
            updated_by=admin_user.id
        )
        db.add(parameter)
        logger.info(f"  ✅ Created parameter: {param_data['parameter_type']} - {param_data['complexity']} ({param_data['effort_hours']}h)")
    
    db.commit()
    logger.info("✅ Parameters seeded successfully (16 parameters)")


def seed_activities(db: Session, admin_user: User):
    """Create initial additional activities"""
    logger.info("Seeding additional activities...")
    
    # Check if activities already exist
    existing_activities = db.query(Activity).first()
    if existing_activities:
        logger.info("  ⚠️  Activities already exist, skipping...")
        return
    
    activities_data = [
        {
            "name": "Test Planning",
            "description": "Create test strategy, test plan, and define test approach",
            "is_active": True
        },
        {
            "name": "Test Environment Setup",
            "description": "Configure test environments, databases, and test tools",
            "is_active": True
        },
        {
            "name": "Defect Management",
            "description": "Log, track, and verify defects throughout testing lifecycle",
            "is_active": True
        },
        {
            "name": "Test Reporting",
            "description": "Create test summary reports, metrics, and dashboards",
            "is_active": True
        },
        {
            "name": "Test Review Meetings",
            "description": "Participate in test case reviews, defect triage, and status meetings",
            "is_active": True
        },
        {
            "name": "UAT Support",
            "description": "Support User Acceptance Testing activities and user training",
            "is_active": True
        },
        {
            "name": "Test Automation Setup",
            "description": "Setup automation framework and create automated test scripts",
            "is_active": True
        },
        {
            "name": "Performance Testing",
            "description": "Design and execute performance, load, and stress tests",
            "is_active": True
        },
        {
            "name": "Security Testing",
            "description": "Conduct security assessments and vulnerability testing",
            "is_active": True
        },
        {
            "name": "Documentation",
            "description": "Create and maintain test documentation, procedures, and guidelines",
            "is_active": True
        }
    ]
    
    for activity_data in activities_data:
        activity = Activity(
            name=activity_data["name"],
            description=activity_data["description"],
            is_active=activity_data["is_active"],
            updated_by=admin_user.id
        )
        db.add(activity)
        logger.info(f"  ✅ Created activity: {activity_data['name']}")
    
    db.commit()
    logger.info(f"✅ Activities seeded successfully ({len(activities_data)} activities)")


def seed_audit_logs(db: Session, admin_user: User):
    """Create initial audit log entries"""
    logger.info("Seeding audit logs...")
    
    audit_entries = [
        {
            "user_id": admin_user.id,
            "action": "system_initialization",
            "entity_type": "system",
            "entity_id": None,
            "details": {"message": "Database initialized with seed data"}
        },
        {
            "user_id": admin_user.id,
            "action": "parameters_created",
            "entity_type": "parameter",
            "entity_id": None,
            "details": {"count": 16, "message": "Initial effort parameters created"}
        },
        {
            "user_id": admin_user.id,
            "action": "activities_created",
            "entity_type": "activity",
            "entity_id": None,
            "details": {"count": 10, "message": "Initial additional activities created"}
        }
    ]
    
    for entry_data in audit_entries:
        audit_log = AuditLog(
            user_id=entry_data["user_id"],
            action=entry_data["action"],
            entity_type=entry_data["entity_type"],
            entity_id=entry_data["entity_id"],
            details=entry_data["details"]
        )
        db.add(audit_log)
    
    db.commit()
    logger.info(f"✅ Audit logs seeded successfully ({len(audit_entries)} entries)")


def print_summary(users):
    """Print summary of seeded data"""
    logger.info("\n" + "="*80)
    logger.info("🎉 DATABASE SEEDING COMPLETED SUCCESSFULLY!")
    logger.info("="*80)
    logger.info("\n📊 SEEDED DATA SUMMARY:")
    logger.info("-" * 80)
    logger.info("\n👥 USERS:")
    for user in users:
        logger.info(f"  • {user.username:20} | {user.role:15} | {user.email}")
    
    logger.info("\n🔧 PARAMETERS:")
    logger.info("  • Requirements Analysis:  4 complexity levels (1h - 8h)")
    logger.info("  • Test Case Design:       4 complexity levels (0.5h - 4h)")
    logger.info("  • Test Case Execution:    4 complexity levels (0.25h - 2h)")
    logger.info("  • Test Data Creation:     4 complexity levels (0.5h - 4h)")
    logger.info("  Total: 16 parameters")
    
    logger.info("\n📋 ACTIVITIES:")
    logger.info("  • Test Planning")
    logger.info("  • Test Environment Setup")
    logger.info("  • Defect Management")
    logger.info("  • Test Reporting")
    logger.info("  • Test Review Meetings")
    logger.info("  • UAT Support")
    logger.info("  • Test Automation Setup")
    logger.info("  • Performance Testing")
    logger.info("  • Security Testing")
    logger.info("  • Documentation")
    logger.info("  Total: 10 activities")
    
    logger.info("\n" + "="*80)
    logger.info("🔐 DEFAULT CREDENTIALS:")
    logger.info("-" * 80)
    logger.info("\n  Test Manager Account:")
    logger.info("    Username: admin")
    logger.info("    Password: Admin123!")
    logger.info("    Role:     test_manager (full access)")
    
    logger.info("\n  Tester Account:")
    logger.info("    Username: tester1")
    logger.info("    Password: Tester123!")
    logger.info("    Role:     tester (operational access)")
    
    logger.info("\n" + "="*80)
    logger.info("🚀 NEXT STEPS:")
    logger.info("-" * 80)
    logger.info("  1. Start the application: uvicorn main:app --reload")
    logger.info("  2. Access API docs: http://localhost:8000/docs")
    logger.info("  3. Login with admin credentials")
    logger.info("  4. Start creating estimations!")
    logger.info("="*80 + "\n")


def main():
    """Main seeding function"""
    logger.info("\n" + "="*80)
    logger.info("🌱 STARTING DATABASE SEEDING PROCESS")
    logger.info("="*80 + "\n")
    
    try:
        # Create tables
        create_tables()
        
        # Get database session
        db = SessionLocal()
        
        try:
            # Seed data in order
            users = seed_users(db)
            admin_user = next((u for u in users if u.role == "test_manager"), users[0])
            
            seed_parameters(db, admin_user)
            seed_activities(db, admin_user)
            seed_audit_logs(db, admin_user)
            
            # Print summary
            print_summary(users)
            
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"\n❌ ERROR during seeding: {str(e)}")
        raise


if __name__ == "__main__":
    main()

# Made with Bob
