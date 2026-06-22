# Testing Estimation Tool - Setup Guide

This guide will walk you through setting up the Testing Estimation Tool development environment from scratch.

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

### Required Software

1. **Python 3.10 or higher**
   - Download from [python.org](https://www.python.org/downloads/)
   - Verify: `python3 --version`

2. **Node.js 16 or higher**
   - Download from [nodejs.org](https://nodejs.org/)
   - Verify: `node --version` and `npm --version`

3. **PostgreSQL 14 or higher**
   - macOS: `brew install postgresql@14`
   - Ubuntu: `sudo apt install postgresql postgresql-contrib`
   - Windows: Download from [postgresql.org](https://www.postgresql.org/download/windows/)
   - Verify: `psql --version`

4. **Git**
   - Download from [git-scm.com](https://git-scm.com/)
   - Verify: `git --version`

### Optional but Recommended

- **VS Code** with Python and Vue extensions
- **Postman** or **Insomnia** for API testing
- **pgAdmin** for database management

---

## 🚀 Step-by-Step Setup

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd testing-estimation-tool
```

### Step 2: Backend Setup

#### 2.1 Navigate to Backend Directory

```bash
cd backend
```

#### 2.2 Create Virtual Environment

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```cmd
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

#### 2.3 Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- FastAPI (web framework)
- SQLAlchemy (ORM)
- PostgreSQL driver
- Authentication libraries
- PDF/Excel generation tools
- Testing tools

#### 2.4 Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` file with your settings:

```env
# Application
APP_NAME=Testing Estimation Tool
DEBUG=True
ENVIRONMENT=development

# Database - UPDATE THESE
DATABASE_URL=postgresql://testuser:testpass@localhost:5432/testing_estimation_db
DB_HOST=localhost
DB_PORT=5432
DB_NAME=testing_estimation_db
DB_USER=testuser
DB_PASSWORD=testpass

# Security - CHANGE IN PRODUCTION
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=600

# CORS
CORS_ORIGINS=["http://localhost:3000","http://localhost:8080"]

# File Upload
MAX_UPLOAD_SIZE_MB=50
UPLOAD_DIR=./uploads

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log
```

#### 2.5 Set Up PostgreSQL Database

**Start PostgreSQL:**

macOS:
```bash
brew services start postgresql@14
```

Linux:
```bash
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

Windows: PostgreSQL should start automatically after installation.

**Create Database and User:**

```bash
# Connect to PostgreSQL
psql -U postgres

# In psql prompt:
CREATE DATABASE testing_estimation_db;
CREATE USER testuser WITH PASSWORD 'testpass';
GRANT ALL PRIVILEGES ON DATABASE testing_estimation_db TO testuser;

# Grant schema privileges (PostgreSQL 15+)
\c testing_estimation_db
GRANT ALL ON SCHEMA public TO testuser;

# Exit
\q
```

**Verify Connection:**

```bash
psql -U testuser -d testing_estimation_db -h localhost
# Enter password: testpass
# If successful, you'll see the psql prompt
\q
```

#### 2.6 Initialize Database

The database tables will be created automatically when you first run the application.

Alternatively, you can use Alembic for migrations (recommended for production):

```bash
# Initialize Alembic (if not already done)
alembic init alembic

# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

#### 2.7 Create Required Directories

```bash
mkdir -p logs
mkdir -p uploads
```

#### 2.8 Start Backend Server

```bash
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Test the API:**

Open your browser and visit:
- API Root: http://localhost:8000
- Health Check: http://localhost:8000/health
- API Docs: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

---

### Step 3: Frontend Setup

#### 3.1 Navigate to Frontend Directory

Open a new terminal (keep backend running) and:

```bash
cd frontend
```

#### 3.2 Install Node Dependencies

```bash
npm install
```

This will install:
- Vue.js 3
- Vue Router
- Pinia (state management)
- Axios (HTTP client)
- UI component library
- Development tools

#### 3.3 Configure Environment

```bash
cp .env.example .env
```

Edit `.env` file:

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_APP_NAME=Testing Estimation Tool
VITE_APP_VERSION=1.0.0
```

#### 3.4 Start Development Server

```bash
npm run dev
```

You should see:
```
VITE v4.x.x  ready in xxx ms

➜  Local:   http://localhost:3000/
➜  Network: use --host to expose
```

**Test the Frontend:**

Open your browser and visit: http://localhost:3000

---

## 🧪 Verify Installation

### Backend Verification

1. **Health Check**
   ```bash
   curl http://localhost:8000/health
   ```
   Expected response:
   ```json
   {
     "status": "healthy",
     "app_name": "Testing Estimation Tool",
     "version": "1.0.0",
     "environment": "development"
   }
   ```

2. **API Documentation**
   - Visit http://localhost:8000/api/docs
   - You should see the Swagger UI with all API endpoints

3. **Database Connection**
   ```bash
   psql -U testuser -d testing_estimation_db -h localhost -c "SELECT version();"
   ```

### Frontend Verification

1. **Development Server**
   - Visit http://localhost:3000
   - You should see the application login page

2. **API Connection**
   - Open browser console (F12)
   - Check for any connection errors
   - Network tab should show successful API calls

---

## 🔧 Troubleshooting

### Backend Issues

#### Port 8000 Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use a different port in .env
PORT=8001
```

#### Database Connection Failed

```bash
# Check PostgreSQL is running
pg_isready

# Check if database exists
psql -U postgres -l | grep testing_estimation

# Verify credentials
psql -U testuser -d testing_estimation_db -h localhost
```

#### Module Import Errors

```bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

#### Permission Errors (PostgreSQL)

```bash
# Connect as postgres user
psql -U postgres -d testing_estimation_db

# Grant all privileges
GRANT ALL PRIVILEGES ON DATABASE testing_estimation_db TO testuser;
GRANT ALL ON SCHEMA public TO testuser;
GRANT ALL ON ALL TABLES IN SCHEMA public TO testuser;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO testuser;
```

### Frontend Issues

#### Port 3000 Already in Use

```bash
# Kill process on port 3000
lsof -i :3000
kill -9 <PID>

# Or configure different port in vite.config.ts
```

#### npm Install Fails

```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
rm -rf node_modules package-lock.json

# Reinstall
npm install
```

#### API Connection Errors

1. Verify backend is running: http://localhost:8000/health
2. Check CORS settings in backend `.env`
3. Verify `VITE_API_URL` in frontend `.env`
4. Check browser console for detailed errors

---

## 📝 Next Steps

After successful setup:

1. **Create Initial Data**
   - Run seed script to create default users and parameters
   - Or manually create via API

2. **Explore API Documentation**
   - Visit http://localhost:8000/api/docs
   - Try out different endpoints

3. **Start Development**
   - Backend: Add new endpoints in `backend/app/api/`
   - Frontend: Add new components in `frontend/src/components/`

4. **Run Tests**
   ```bash
   # Backend
   cd backend
   pytest

   # Frontend
   cd frontend
   npm run test
   ```

---

## 🔐 Default Credentials

After running the seed script, use these credentials:

**Test Manager:**
- Username: `admin`
- Password: `admin123`

**Tester:**
- Username: `tester`
- Password: `tester123`

⚠️ **Important:** Change these passwords before deploying to production!

---

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Vue.js Documentation](https://vuejs.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)

---

## 🆘 Getting Help

If you encounter issues:

1. Check this troubleshooting guide
2. Review the logs:
   - Backend: `backend/logs/app.log`
   - Frontend: Browser console (F12)
3. Check existing GitHub issues
4. Create a new issue with:
   - Error message
   - Steps to reproduce
   - Environment details (OS, Python version, etc.)

---

## ✅ Setup Checklist

- [ ] Python 3.10+ installed
- [ ] Node.js 16+ installed
- [ ] PostgreSQL 14+ installed
- [ ] Repository cloned
- [ ] Backend virtual environment created
- [ ] Backend dependencies installed
- [ ] Backend `.env` configured
- [ ] PostgreSQL database created
- [ ] Backend server starts successfully
- [ ] API documentation accessible
- [ ] Frontend dependencies installed
- [ ] Frontend `.env` configured
- [ ] Frontend server starts successfully
- [ ] Frontend can connect to backend
- [ ] Default users created (optional)

---

**Setup Complete!** 🎉

You're now ready to start developing the Testing Estimation Tool.

For development guidelines, see [CONTRIBUTING.md](CONTRIBUTING.md)
For deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md)