# GitHub Setup Guide

## Complete Guide to Setting Up the Testing Estimation Tool on GitHub

This guide will walk you through setting up the project on GitHub, including repository creation, CI/CD pipelines, and collaboration workflows.

---

## 📋 Table of Contents

1. [Initial Repository Setup](#initial-repository-setup)
2. [Git Configuration](#git-configuration)
3. [First Commit and Push](#first-commit-and-push)
4. [Branch Strategy](#branch-strategy)
5. [GitHub Actions CI/CD](#github-actions-cicd)
6. [Repository Settings](#repository-settings)
7. [Collaboration Workflow](#collaboration-workflow)
8. [Best Practices](#best-practices)

---

## 1. Initial Repository Setup

### Step 1: Create GitHub Repository

1. Go to [GitHub](https://github.com) and sign in
2. Click the "+" icon in the top right → "New repository"
3. Fill in repository details:
   - **Repository name**: `testing-estimation-tool`
   - **Description**: "Web application for test managers to generate preliminary testing effort estimations"
   - **Visibility**: Private (recommended) or Public
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
4. Click "Create repository"

### Step 2: Note Your Repository URL

GitHub will show you the repository URL:
```
https://github.com/YOUR_USERNAME/testing-estimation-tool.git
```

---

## 2. Git Configuration

### Initialize Git (if not already done)

```bash
cd /Users/mauricioeduardorangelgranados/Desktop/BoBathon_TestMastersMERG

# Initialize git repository
git init

# Configure your identity
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### Verify .gitignore is Present

We already have a `.gitignore` file that excludes:
- Python cache files (`__pycache__`, `*.pyc`)
- Virtual environments (`venv/`, `.env`)
- IDE files (`.vscode/`, `.idea/`)
- Database files (`*.db`, `*.sqlite`)
- Environment variables (`.env`)
- Test coverage reports

---

## 3. First Commit and Push

### Step 1: Add Remote Repository

```bash
# Add GitHub as remote origin
git remote add origin https://github.com/YOUR_USERNAME/testing-estimation-tool.git

# Verify remote was added
git remote -v
```

### Step 2: Stage All Files

```bash
# Add all files to staging
git add .

# Check what will be committed
git status
```

### Step 3: Create Initial Commit

```bash
# Create initial commit
git commit -m "Initial commit: Testing Estimation Tool

- Complete backend API with FastAPI
- Database models for users, parameters, activities, estimations
- Authentication and authorization system
- Comprehensive test suite (80+ tests)
- Seed data script for initialization
- Complete documentation

Phases completed:
- Phase 1: Foundation (models, security, structure)
- Phase 2: Core Features (schemas, API endpoints)
- Phase 3: Testing & Refinement (tests, seed data, docs)"
```

### Step 4: Push to GitHub

```bash
# Push to main branch
git branch -M main
git push -u origin main
```

---

## 4. Branch Strategy

### Recommended Branch Structure

```
main (production-ready code)
├── develop (integration branch)
│   ├── feature/calculation-engine
│   ├── feature/estimation-crud
│   ├── feature/frontend-vue
│   ├── feature/reporting-pdf
│   └── bugfix/issue-description
```

### Create Development Branch

```bash
# Create and switch to develop branch
git checkout -b develop

# Push develop branch to GitHub
git push -u origin develop
```

### Working with Feature Branches

```bash
# Create feature branch from develop
git checkout develop
git checkout -b feature/calculation-engine

# Make changes and commit
git add .
git commit -m "feat: implement calculation engine service"

# Push feature branch
git push -u origin feature/calculation-engine

# Create Pull Request on GitHub
# After approval, merge to develop
```

### Branch Naming Convention

- `feature/description` - New features
- `bugfix/description` - Bug fixes
- `hotfix/description` - Urgent production fixes
- `docs/description` - Documentation updates
- `test/description` - Test additions/updates
- `refactor/description` - Code refactoring

---

## 5. GitHub Actions CI/CD

### Create CI/CD Pipeline

Create `.github/workflows/ci.yml`:

```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main, develop ]

jobs:
  test:
    name: Run Tests
    runs-on: ubuntu-latest
    
    strategy:
      matrix:
        python-version: [3.11]
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v3
    
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Cache pip dependencies
      uses: actions/cache@v3
      with:
        path: ~/.cache/pip
        key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
        restore-keys: |
          ${{ runner.os }}-pip-
    
    - name: Install dependencies
      run: |
        cd backend
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-asyncio pytest-cov
    
    - name: Run tests with coverage
      run: |
        cd backend
        pytest --cov=app --cov-report=xml --cov-report=html --cov-report=term
    
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3
      with:
        file: ./backend/coverage.xml
        flags: unittests
        name: codecov-umbrella
        fail_ci_if_error: false
    
    - name: Archive coverage report
      uses: actions/upload-artifact@v3
      with:
        name: coverage-report
        path: backend/htmlcov/

  lint:
    name: Code Quality
    runs-on: ubuntu-latest
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: 3.11
    
    - name: Install linting tools
      run: |
        python -m pip install --upgrade pip
        pip install flake8 black isort mypy
    
    - name: Run flake8
      run: |
        cd backend
        flake8 app --count --select=E9,F63,F7,F82 --show-source --statistics
        flake8 app --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
    
    - name: Check code formatting with black
      run: |
        cd backend
        black --check app
    
    - name: Check import sorting with isort
      run: |
        cd backend
        isort --check-only app

  security:
    name: Security Scan
    runs-on: ubuntu-latest
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v3
    
    - name: Run Bandit security scan
      run: |
        pip install bandit
        cd backend
        bandit -r app -f json -o bandit-report.json || true
    
    - name: Upload security report
      uses: actions/upload-artifact@v3
      with:
        name: security-report
        path: backend/bandit-report.json
```

### Create Deployment Workflow

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches: [ main ]
    tags:
      - 'v*'

jobs:
  deploy:
    name: Deploy Application
    runs-on: ubuntu-latest
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: 3.11
    
    - name: Install dependencies
      run: |
        cd backend
        pip install -r requirements.txt
    
    - name: Run database migrations
      run: |
        cd backend
        # Add migration commands here
        echo "Running migrations..."
    
    - name: Deploy to server
      run: |
        echo "Deploying to production..."
        # Add deployment commands here
```

---

## 6. Repository Settings

### Configure Branch Protection Rules

1. Go to repository → Settings → Branches
2. Add rule for `main` branch:
   - ✅ Require pull request reviews before merging
   - ✅ Require status checks to pass before merging
   - ✅ Require branches to be up to date before merging
   - ✅ Include administrators
   - ✅ Require linear history

3. Add rule for `develop` branch:
   - ✅ Require status checks to pass before merging
   - ✅ Require branches to be up to date before merging

### Add Repository Secrets

For CI/CD and deployment:

1. Go to Settings → Secrets and variables → Actions
2. Add secrets:
   - `DATABASE_URL` - Production database URL
   - `SECRET_KEY` - JWT secret key
   - `DEPLOY_KEY` - SSH key for deployment
   - `CODECOV_TOKEN` - Codecov integration token

### Enable GitHub Features

1. **Issues**: Enable for bug tracking and feature requests
2. **Projects**: Create project board for task management
3. **Wiki**: Enable for additional documentation
4. **Discussions**: Enable for community Q&A

---

## 7. Collaboration Workflow

### Pull Request Template

Create `.github/PULL_REQUEST_TEMPLATE.md`:

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Tests added/updated

## Related Issues
Closes #(issue number)

## Screenshots (if applicable)
```

### Issue Templates

Create `.github/ISSUE_TEMPLATE/bug_report.md`:

```markdown
---
name: Bug Report
about: Create a report to help us improve
title: '[BUG] '
labels: bug
assignees: ''
---

**Describe the bug**
A clear description of the bug.

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '...'
3. See error

**Expected behavior**
What you expected to happen.

**Screenshots**
If applicable, add screenshots.

**Environment:**
 - OS: [e.g. macOS, Windows, Linux]
 - Python Version: [e.g. 3.11]
 - Browser: [e.g. Chrome, Firefox]

**Additional context**
Any other context about the problem.
```

Create `.github/ISSUE_TEMPLATE/feature_request.md`:

```markdown
---
name: Feature Request
about: Suggest an idea for this project
title: '[FEATURE] '
labels: enhancement
assignees: ''
---

**Is your feature request related to a problem?**
A clear description of the problem.

**Describe the solution you'd like**
A clear description of what you want to happen.

**Describe alternatives you've considered**
Alternative solutions or features you've considered.

**Additional context**
Any other context or screenshots about the feature request.
```

---

## 8. Best Practices

### Commit Message Convention

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```bash
git commit -m "feat(auth): add JWT token refresh endpoint"
git commit -m "fix(estimation): correct weighted average calculation"
git commit -m "docs(api): update parameter endpoint documentation"
git commit -m "test(models): add tests for estimation model"
```

### Code Review Checklist

Before requesting review:
- [ ] Code is self-documenting with clear variable names
- [ ] Complex logic has explanatory comments
- [ ] All tests pass locally
- [ ] No console.log or debug statements
- [ ] Error handling is comprehensive
- [ ] Security best practices followed
- [ ] Performance considerations addressed

### Git Commands Quick Reference

```bash
# Check status
git status

# Create feature branch
git checkout -b feature/my-feature

# Stage changes
git add .
git add specific-file.py

# Commit changes
git commit -m "feat: add new feature"

# Push to remote
git push origin feature/my-feature

# Update from remote
git pull origin develop

# Merge develop into feature branch
git checkout feature/my-feature
git merge develop

# Delete local branch
git branch -d feature/my-feature

# Delete remote branch
git push origin --delete feature/my-feature

# View commit history
git log --oneline --graph --all

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Discard local changes
git checkout -- filename
git reset --hard HEAD
```

---

## 🚀 Quick Start Commands

### Initial Setup
```bash
# Navigate to project
cd /Users/mauricioeduardorangelgranados/Desktop/BoBathon_TestMastersMERG

# Initialize and push to GitHub
git init
git add .
git commit -m "Initial commit: Testing Estimation Tool"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/testing-estimation-tool.git
git push -u origin main

# Create develop branch
git checkout -b develop
git push -u origin develop
```

### Daily Workflow
```bash
# Start new feature
git checkout develop
git pull origin develop
git checkout -b feature/my-feature

# Work on feature
# ... make changes ...
git add .
git commit -m "feat: implement feature"
git push -u origin feature/my-feature

# Create Pull Request on GitHub
# After approval and merge, clean up
git checkout develop
git pull origin develop
git branch -d feature/my-feature
```

---

## 📚 Additional Resources

- [GitHub Docs](https://docs.github.com/)
- [Git Documentation](https://git-scm.com/doc)
- [GitHub Actions](https://docs.github.com/en/actions)
- [Conventional Commits](https://www.conventionalcommits.org/)
- [Git Flow](https://nvie.com/posts/a-successful-git-branching-model/)

---

## 🆘 Troubleshooting

### Common Issues

**1. Authentication Failed**
```bash
# Use personal access token instead of password
# Generate token: GitHub → Settings → Developer settings → Personal access tokens
git remote set-url origin https://YOUR_TOKEN@github.com/YOUR_USERNAME/testing-estimation-tool.git
```

**2. Merge Conflicts**
```bash
# Update your branch
git checkout feature/my-feature
git fetch origin
git merge origin/develop

# Resolve conflicts in files
# Then:
git add .
git commit -m "merge: resolve conflicts with develop"
git push
```

**3. Accidentally Committed to Wrong Branch**
```bash
# Move commits to correct branch
git checkout correct-branch
git cherry-pick <commit-hash>
git checkout wrong-branch
git reset --hard HEAD~1
```

---

## 📞 Support

For questions or issues:
1. Check existing GitHub Issues
2. Create new issue with appropriate template
3. Contact development team

---

**Last Updated**: 2024
**Maintained By**: Development Team