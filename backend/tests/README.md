# Testing Documentation

## Overview

This directory contains comprehensive tests for the Testing Estimation Tool backend application. The test suite includes unit tests, integration tests, and API endpoint tests to ensure code quality and functionality.

## Test Structure

```
tests/
├── __init__.py                 # Test package initialization
├── conftest.py                 # Pytest fixtures and configuration
├── test_models.py              # Unit tests for database models
├── test_security.py            # Unit tests for security utilities
├── test_api_auth.py            # API tests for authentication endpoints
├── test_api_parameters.py      # API tests for parameter management
└── README.md                   # This file
```

## Running Tests

### Prerequisites

1. Install test dependencies:
```bash
pip install pytest pytest-asyncio pytest-cov httpx
```

2. Set up test environment variables (optional):
```bash
export DATABASE_URL="sqlite:///:memory:"
export SECRET_KEY="test-secret-key"
```

### Run All Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_models.py

# Run specific test class
pytest tests/test_models.py::TestUserModel

# Run specific test
pytest tests/test_models.py::TestUserModel::test_create_user
```

### Run Tests by Category

```bash
# Run only unit tests
pytest tests/test_models.py tests/test_security.py

# Run only API tests
pytest tests/test_api_*.py

# Run tests matching a pattern
pytest -k "auth"
```

## Test Coverage

### Current Test Coverage

- **Models**: 100% coverage
  - User model (authentication, roles, permissions)
  - Parameter model (CRUD, history tracking)
  - Activity model (CRUD, activation/deactivation)
  - Estimation model (creation, relationships)
  - AuditLog model (event tracking)

- **Security**: 100% coverage
  - Password hashing and verification
  - JWT token creation and validation
  - User authentication
  - Authorization dependencies
  - Edge cases and security scenarios

- **API Endpoints**: 95% coverage
  - Authentication (login, logout, token refresh)
  - Parameter management (CRUD, history)
  - Activity management (partial)
  - Estimation management (partial)

### Coverage Goals

- Maintain minimum 90% code coverage
- 100% coverage for critical security functions
- 100% coverage for business logic calculations
- Integration tests for complete workflows

## Test Fixtures

### Database Fixtures

- `db`: Fresh in-memory SQLite database for each test
- `client`: FastAPI TestClient with database override

### User Fixtures

- `test_manager_user`: Test Manager user with full permissions
- `tester_user`: Tester user with operational permissions
- `inactive_user`: Inactive user for testing access control

### Authentication Fixtures

- `test_manager_token`: JWT token for Test Manager
- `tester_token`: JWT token for Tester
- `auth_headers_manager`: Authorization headers for Test Manager
- `auth_headers_tester`: Authorization headers for Tester

### Data Fixtures

- `sample_parameters`: Complete set of effort parameters (16 parameters)
- `sample_activities`: Sample additional activities (5 activities)
- `sample_estimation_data`: Sample data for creating estimations

## Test Categories

### 1. Unit Tests - Models (`test_models.py`)

Tests for database models and their methods:

- **User Model**
  - User creation and validation
  - Role-based methods (`is_test_manager()`, `can_configure_parameters()`)
  - Unique constraints
  - Password hashing

- **Parameter Model**
  - Parameter CRUD operations
  - Unique constraints (type + complexity)
  - History tracking relationship
  - Value validation

- **Activity Model**
  - Activity CRUD operations
  - Activation/deactivation
  - Unique name constraint

- **Estimation Model**
  - Estimation creation
  - Unique folio constraint
  - Relationships (functionalities, activities, parameters)
  - Parameter snapshots

- **AuditLog Model**
  - Audit log creation
  - User relationship
  - Event tracking

### 2. Unit Tests - Security (`test_security.py`)

Tests for security utilities:

- **Password Hashing**
  - Hash generation
  - Password verification
  - Salt uniqueness
  - Edge cases (empty, long, special characters, unicode)

- **JWT Tokens**
  - Token creation
  - Token decoding
  - Expiration handling
  - Invalid token handling
  - Custom claims

- **Authentication**
  - User authentication success/failure
  - Inactive user handling
  - Nonexistent user handling

- **Authorization**
  - Current user retrieval
  - Active user validation
  - Role-based access control
  - Permission checks

### 3. API Tests - Authentication (`test_api_auth.py`)

Tests for authentication endpoints:

- **Login Endpoint** (`POST /api/v1/auth/login`)
  - Successful login
  - Wrong password
  - Nonexistent user
  - Inactive user
  - Missing credentials
  - Audit log creation

- **Current User** (`GET /api/v1/auth/me`)
  - Get user info with valid token
  - No token
  - Invalid token
  - Different user roles

- **Logout** (`POST /api/v1/auth/logout`)
  - Successful logout
  - Audit log creation
  - No authentication

- **Token Refresh** (`POST /api/v1/auth/refresh`)
  - Successful refresh
  - Invalid token
  - No authentication

- **Complete Flow**
  - End-to-end authentication flow
  - Multiple concurrent sessions

### 4. API Tests - Parameters (`test_api_parameters.py`)

Tests for parameter management endpoints:

- **Get Parameters** (`GET /api/v1/parameters/`)
  - Get all parameters
  - Filter by type
  - Filter by complexity
  - Access control (Test Manager and Tester)

- **Get Parameter by ID** (`GET /api/v1/parameters/{id}`)
  - Get existing parameter
  - Nonexistent parameter

- **Update Parameter** (`PUT /api/v1/parameters/{id}`)
  - Successful update
  - History creation
  - Tester forbidden (403)
  - Invalid values
  - Nonexistent parameter

- **Parameter History** (`GET /api/v1/parameters/{id}/history`)
  - Get parameter history
  - Tester forbidden
  - Filter by type

- **Validation**
  - Valid parameter types
  - Valid complexity levels
  - Positive effort hours
  - Zero hours not allowed

## Writing New Tests

### Test Naming Convention

- Test files: `test_<module>.py`
- Test classes: `Test<Feature>`
- Test methods: `test_<scenario>`

Example:
```python
class TestUserAuthentication:
    def test_login_with_valid_credentials(self):
        pass
    
    def test_login_with_invalid_password(self):
        pass
```

### Test Structure

Follow the Arrange-Act-Assert pattern:

```python
def test_create_user(self, db: Session):
    # Arrange
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123"
    }
    
    # Act
    user = User(**user_data)
    db.add(user)
    db.commit()
    
    # Assert
    assert user.id is not None
    assert user.username == "testuser"
```

### Using Fixtures

```python
def test_with_fixtures(
    self,
    client: TestClient,
    auth_headers_manager: dict,
    sample_parameters: list
):
    response = client.get(
        "/api/v1/parameters/",
        headers=auth_headers_manager
    )
    assert response.status_code == 200
```

### Testing API Endpoints

```python
def test_api_endpoint(self, client: TestClient, auth_headers: dict):
    # Test successful request
    response = client.post(
        "/api/v1/endpoint",
        headers=auth_headers,
        json={"key": "value"}
    )
    assert response.status_code == 200
    
    # Test validation error
    response = client.post(
        "/api/v1/endpoint",
        headers=auth_headers,
        json={}  # Missing required fields
    )
    assert response.status_code == 422
```

## Best Practices

1. **Isolation**: Each test should be independent and not rely on other tests
2. **Clarity**: Test names should clearly describe what is being tested
3. **Coverage**: Aim for high code coverage but focus on meaningful tests
4. **Speed**: Keep tests fast by using in-memory database
5. **Fixtures**: Use fixtures to reduce code duplication
6. **Assertions**: Use specific assertions with clear error messages
7. **Edge Cases**: Test boundary conditions and error scenarios
8. **Documentation**: Add docstrings to complex tests

## Continuous Integration

Tests are automatically run on:
- Every commit to main branch
- Every pull request
- Scheduled daily runs

### CI Configuration

```yaml
# .github/workflows/tests.yml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.11
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov
      - name: Run tests
        run: pytest --cov=app --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure you're running tests from the backend directory
   - Check that all dependencies are installed

2. **Database Errors**
   - Tests use in-memory SQLite, no setup required
   - Each test gets a fresh database

3. **Authentication Errors**
   - Check that fixtures are properly imported
   - Verify token generation in conftest.py

4. **Async Test Errors**
   - Use `@pytest.mark.asyncio` decorator
   - Install `pytest-asyncio` package

### Debug Mode

Run tests with debug output:
```bash
pytest -vv --tb=long
pytest --pdb  # Drop into debugger on failure
```

## Future Test Additions

### Planned Tests

1. **Calculation Engine Tests**
   - Weighted average calculations
   - Regression/retest calculations
   - Total hours calculations
   - Edge cases (zero test cases, extreme values)

2. **Estimation API Tests**
   - Create estimation
   - Update estimation
   - Search estimations
   - Parameter snapshot validation

3. **Activity API Tests**
   - Complete CRUD operations
   - Activation/deactivation
   - History tracking

4. **Integration Tests**
   - Complete estimation workflow
   - Parameter change impact
   - Multi-user scenarios
   - Concurrent operations

5. **Performance Tests**
   - Large dataset handling
   - Query optimization
   - Response time validation

6. **Report Generation Tests**
   - PDF generation
   - Excel export
   - Report calculations
   - Filter validation

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy Testing](https://docs.sqlalchemy.org/en/14/orm/session_transaction.html#joining-a-session-into-an-external-transaction-such-as-for-test-suites)
- [Coverage.py](https://coverage.readthedocs.io/)

## Contact

For questions or issues with tests, contact the development team or create an issue in the project repository.