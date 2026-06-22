# Testing Estimation Tool

A comprehensive web application for Test Managers and Testers to generate preliminary testing effort estimations based on configurable parameters.

## 📋 Overview

The Testing Estimation Tool helps teams:
- Create accurate test effort estimations
- Configure and calibrate estimation parameters
- Track estimation history and changes
- Generate comprehensive reports
- Export estimations to PDF and Excel

## 🏗️ Architecture

- **Frontend**: Vue.js 3 with TypeScript
- **Backend**: Python FastAPI
- **Database**: PostgreSQL
- **Authentication**: JWT tokens

## 📁 Project Structure

```
testing-estimation-tool/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── models/         # SQLAlchemy models
│   │   ├── api/            # API endpoints
│   │   ├── services/       # Business logic
│   │   ├── schemas/        # Pydantic schemas
│   │   └── utils/          # Utility functions
│   ├── tests/              # Backend tests
│   ├── main.py             # Application entry point
│   ├── config.py           # Configuration
│   └── requirements.txt    # Python dependencies
├── frontend/               # Vue.js frontend
│   ├── src/
│   │   ├── components/     # Vue components
│   │   ├── views/          # Page views
│   │   ├── router/         # Vue Router
│   │   ├── store/          # Vuex/Pinia store
│   │   └── services/       # API services
│   ├── public/             # Static assets
│   └── package.json        # Node dependencies
├── docs/                   # Documentation
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 16+
- PostgreSQL 14+
- Git

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd testing-estimation-tool
   ```

2. **Create Python virtual environment**
   ```bash
   cd backend
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials and settings
   ```

5. **Create database**
   ```bash
   # Using PostgreSQL command line
   createdb testing_estimation_db
   
   # Or using psql
   psql -U postgres
   CREATE DATABASE testing_estimation_db;
   \q
   ```

6. **Run database migrations** (once Alembic is set up)
   ```bash
   alembic upgrade head
   ```

7. **Start the backend server**
   ```bash
   python main.py
   ```

   The API will be available at:
   - API: http://localhost:8000
   - Docs: http://localhost:8000/api/docs
   - ReDoc: http://localhost:8000/api/redoc

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your API URL
   ```

4. **Start development server**
   ```bash
   npm run dev
   ```

   The application will be available at http://localhost:3000

## 🗄️ Database Setup

### PostgreSQL Installation

**macOS (using Homebrew)**
```bash
brew install postgresql@14
brew services start postgresql@14
```

**Ubuntu/Debian**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

**Windows**
Download and install from [PostgreSQL official website](https://www.postgresql.org/download/windows/)

### Create Database and User

```sql
-- Connect to PostgreSQL
psql -U postgres

-- Create database
CREATE DATABASE testing_estimation_db;

-- Create user
CREATE USER testuser WITH PASSWORD 'testpass';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE testing_estimation_db TO testuser;

-- Exit
\q
```

## 🔧 Configuration

### Backend Configuration (.env)

```env
# Application
APP_NAME=Testing Estimation Tool
DEBUG=True
ENVIRONMENT=development

# Database
DATABASE_URL=postgresql://testuser:testpass@localhost:5432/testing_estimation_db

# Security
SECRET_KEY=your-secret-key-here-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=600

# CORS
CORS_ORIGINS=["http://localhost:3000"]

# File Upload
MAX_UPLOAD_SIZE_MB=50
UPLOAD_DIR=./uploads
```

### Frontend Configuration (.env)

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_APP_NAME=Testing Estimation Tool
```

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

### Key Endpoints

#### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/auth/me` - Get current user

#### Parameters
- `GET /api/v1/parameters` - List all parameters
- `PUT /api/v1/parameters/{id}` - Update parameter
- `GET /api/v1/parameters/history` - Get parameter history

#### Estimations
- `GET /api/v1/estimations` - List estimations
- `POST /api/v1/estimations` - Create estimation
- `GET /api/v1/estimations/{id}` - Get estimation details
- `PUT /api/v1/estimations/{id}` - Update estimation
- `POST /api/v1/estimations/{id}/duplicate` - Duplicate estimation

#### Reports
- `GET /api/v1/reports/client` - Client report
- `GET /api/v1/reports/project` - Project report
- `GET /api/v1/reports/period` - Period report

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest
pytest --cov=app tests/  # With coverage
```

### Frontend Tests

```bash
cd frontend
npm run test
npm run test:coverage  # With coverage
```

## 🔐 Default Users

After initial setup, the following default users are available:

**Test Manager**
- Username: `admin`
- Password: `admin123`
- Role: Test Manager (full access)

**Tester**
- Username: `tester`
- Password: `tester123`
- Role: Tester (operational access)

⚠️ **Important**: Change these passwords in production!

## 📊 Key Features

### For Test Managers
- ✅ Configure effort parameters by complexity
- ✅ Manage additional activities catalog
- ✅ View complete change history
- ✅ Access all reports and analytics
- ✅ Export data to PDF and Excel

### For Testers
- ✅ Create new estimations
- ✅ Edit and duplicate estimations
- ✅ Upload supporting documents
- ✅ Search and filter estimations
- ✅ Generate basic reports

## 🧮 Calculation Engine

The tool uses a sophisticated calculation engine with the following key formulas:

### Weighted Average (Critical)
```
Weighted_Avg = Σ(TC_per_complexity × Execution_Hours_per_complexity) / Total_TC
```

### Regression & Retest
```
Regression_Hours = (Total_TC × Regression_%) × Weighted_Avg
Retest_Hours = (Total_TC × Retest_%) × Weighted_Avg
```

### Total Estimation
```
Total = Design_Hours + Execution_Hours + Data_Hours + 
        Regression_Hours + Retest_Hours + Activities_Hours
```

## 📖 Documentation

- [Development Plan](docs/Testing_Estimation_Tool_Development_Plan.md)
- [Quick Reference](docs/Quick_Reference_Summary.md)
- [API Documentation](http://localhost:8000/api/docs) (when running)

## 🛠️ Development

### Code Style

**Backend (Python)**
```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy .
```

**Frontend (TypeScript/Vue)**
```bash
# Lint
npm run lint

# Format
npm run format
```

### Git Workflow

1. Create feature branch: `git checkout -b feature/your-feature`
2. Make changes and commit: `git commit -m "Add feature"`
3. Push branch: `git push origin feature/your-feature`
4. Create Pull Request

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Check PostgreSQL is running
pg_isready

# Check connection
psql -U testuser -d testing_estimation_db -h localhost
```

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Module Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## 📝 License

[Your License Here]

## 👥 Contributors

[Your Team Here]

## 📞 Support

For issues and questions:
- Create an issue on GitHub
- Contact: [your-email@example.com]

## 🗺️ Roadmap

### Phase 1: Foundation ✅
- Database schema
- Authentication system
- Basic API endpoints

### Phase 2: Core Features (In Progress)
- Estimation engine
- Parameter management
- Document upload

### Phase 3: Reporting
- Client reports
- Project reports
- Analytics dashboard

### Phase 4: Advanced Features
- Excel import/export
- Advanced analytics
- Email notifications

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Status**: In Development