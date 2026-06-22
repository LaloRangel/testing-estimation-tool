#!/bin/bash

# Testing Estimation Tool - Backend Setup Script
# This script sets up the backend development environment

set -e  # Exit on error

echo "=========================================="
echo "Testing Estimation Tool - Backend Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Check PostgreSQL
echo ""
echo "Checking PostgreSQL..."
if command -v psql &> /dev/null; then
    echo "PostgreSQL is installed"
else
    echo "Warning: PostgreSQL not found. Please install PostgreSQL 14+"
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created"
else
    echo "Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
echo ""
if [ ! -f ".env" ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo ".env file created. Please update it with your configuration."
else
    echo ".env file already exists"
fi

# Create necessary directories
echo ""
echo "Creating necessary directories..."
mkdir -p logs
mkdir -p uploads
echo "Directories created"

# Database setup instructions
echo ""
echo "=========================================="
echo "Database Setup Instructions"
echo "=========================================="
echo ""
echo "1. Make sure PostgreSQL is running:"
echo "   macOS: brew services start postgresql@14"
echo "   Linux: sudo systemctl start postgresql"
echo ""
echo "2. Create database and user:"
echo "   psql -U postgres"
echo "   CREATE DATABASE testing_estimation_db;"
echo "   CREATE USER testuser WITH PASSWORD 'testpass';"
echo "   GRANT ALL PRIVILEGES ON DATABASE testing_estimation_db TO testuser;"
echo "   \\q"
echo ""
echo "3. Update .env file with your database credentials"
echo ""

# Alembic setup (will be created later)
echo "=========================================="
echo "Next Steps"
echo "=========================================="
echo ""
echo "1. Update .env file with your configuration"
echo "2. Set up the database (see instructions above)"
echo "3. Run database migrations: alembic upgrade head"
echo "4. Start the server: python main.py"
echo ""
echo "API will be available at:"
echo "  - http://localhost:8000"
echo "  - Docs: http://localhost:8000/api/docs"
echo ""
echo "Setup complete!"

# Made with Bob
