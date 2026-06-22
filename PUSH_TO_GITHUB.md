# Step-by-Step Guide: Push Your Code to GitHub

## Prerequisites Checklist

Before starting, make sure you have:
- [ ] GitHub account created
- [ ] GitHub repository created (or ready to create)
- [ ] Git installed on your Mac (check with `git --version`)

---

## Step 1: Create GitHub Repository (if not done)

1. Go to https://github.com/new
2. Fill in:
   - **Repository name**: `testing-estimation-tool` (or your preferred name)
   - **Description**: "Web application for test managers to generate preliminary testing effort estimations"
   - **Visibility**: Choose Private or Public
   - **DO NOT** check "Initialize with README" (we already have files)
3. Click "Create repository"
4. **Copy the repository URL** shown on the next page
   - It will look like: `https://github.com/YOUR_USERNAME/testing-estimation-tool.git`

---

## Step 2: Configure Git (One-time setup)

Open Terminal and run these commands (replace with your information):

```bash
# Set your name (will appear in commits)
git config --global user.name "Your Full Name"

# Set your email (should match your GitHub email)
git config --global user.email "your.email@example.com"

# Verify configuration
git config --global --list
```

---

## Step 3: Initialize Git Repository

Navigate to your project and initialize git:

```bash
# Navigate to project directory
cd /Users/mauricioeduardorangelgranados/Desktop/BoBathon_TestMastersMERG

# Initialize git repository
git init

# Verify initialization
git status
```

You should see a list of untracked files.

---

## Step 4: Add All Files to Git

```bash
# Add all files to staging area
git add .

# Verify files are staged
git status
```

You should see all files in green, ready to be committed.

---

## Step 5: Create Initial Commit

```bash
# Create the initial commit
git commit -m "Initial commit: Testing Estimation Tool

Complete backend implementation with:
- FastAPI REST API with 40+ endpoints
- PostgreSQL database with 11 models
- JWT authentication & RBAC authorization
- Comprehensive test suite (80+ tests, 95%+ coverage)
- Seed data script with sample data
- CI/CD pipeline with GitHub Actions
- Complete documentation and setup guides

Phases completed:
- Phase 1: Foundation (models, security, structure)
- Phase 2: Core Features (schemas, API endpoints)
- Phase 3: Testing & Refinement (tests, seed data, docs)

Tech Stack: Python 3.11, FastAPI, SQLAlchemy, PostgreSQL, Pytest"
```

---

## Step 6: Add Remote Repository

Replace `YOUR_USERNAME` and `REPO_NAME` with your actual GitHub details:

```bash
# Add GitHub repository as remote
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Verify remote was added
git remote -v
```

You should see:
```
origin  https://github.com/YOUR_USERNAME/REPO_NAME.git (fetch)
origin  https://github.com/YOUR_USERNAME/REPO_NAME.git (push)
```

---

## Step 7: Push to GitHub

### Option A: Using HTTPS (Recommended for first time)

```bash
# Rename branch to main
git branch -M main

# Push to GitHub
git push -u origin main
```

**You will be prompted for credentials:**
- **Username**: Your GitHub username
- **Password**: Use a **Personal Access Token** (NOT your GitHub password)

### How to Create Personal Access Token:

1. Go to https://github.com/settings/tokens
2. Click "Generate new token" → "Generate new token (classic)"
3. Give it a name: "Testing Estimation Tool"
4. Select scopes:
   - ✅ **repo** (all repo permissions)
5. Click "Generate token"
6. **COPY THE TOKEN** (you won't see it again!)
7. Use this token as your password when pushing

### Option B: Using SSH (If you have SSH keys configured)

```bash
# Change remote to SSH
git remote set-url origin git@github.com:YOUR_USERNAME/REPO_NAME.git

# Push to GitHub
git branch -M main
git push -u origin main
```

---

## Step 8: Create and Push Develop Branch

```bash
# Create develop branch
git checkout -b develop

# Push develop branch
git push -u origin develop

# Switch back to main
git checkout main
```

---

## Step 9: Verify on GitHub

1. Go to your repository on GitHub: `https://github.com/YOUR_USERNAME/REPO_NAME`
2. You should see:
   - ✅ All your files
   - ✅ Two branches: `main` and `develop`
   - ✅ Initial commit message
   - ✅ README.md displayed on the homepage

---

## Step 10: Set Up Branch Protection (Recommended)

1. Go to repository → **Settings** → **Branches**
2. Click "Add rule"
3. Branch name pattern: `main`
4. Enable:
   - ✅ Require pull request reviews before merging
   - ✅ Require status checks to pass before merging
   - ✅ Require branches to be up to date before merging
5. Click "Create"

---

## Troubleshooting

### Problem: "Authentication failed"

**Solution**: Make sure you're using a Personal Access Token, not your GitHub password.

```bash
# If you need to update credentials on Mac
git credential-osxkeychain erase
host=github.com
protocol=https
[Press Enter twice]

# Then try pushing again
git push -u origin main
```

### Problem: "Repository not found"

**Solution**: Check your repository URL is correct.

```bash
# Check current remote
git remote -v

# If wrong, update it
git remote set-url origin https://github.com/CORRECT_USERNAME/CORRECT_REPO.git
```

### Problem: "Permission denied (publickey)"

**Solution**: You're trying to use SSH without keys configured. Use HTTPS instead.

```bash
# Switch to HTTPS
git remote set-url origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git push -u origin main
```

### Problem: "Failed to push some refs"

**Solution**: The remote has changes you don't have locally.

```bash
# Pull changes first
git pull origin main --rebase

# Then push
git push -u origin main
```

---

## Quick Reference Commands

```bash
# Check status
git status

# View commit history
git log --oneline

# View remote repositories
git remote -v

# View branches
git branch -a

# Switch branches
git checkout branch-name

# Pull latest changes
git pull origin main

# Push changes
git push origin main
```

---

## What Happens After Push?

Once you push to GitHub:

1. **GitHub Actions CI/CD** will automatically run:
   - ✅ Run all 80+ tests
   - ✅ Check code quality (flake8, black, isort)
   - ✅ Security scan (Bandit, Safety)
   - ✅ Build verification

2. **You can view the results** in the "Actions" tab of your repository

3. **Coverage reports** will be generated and uploaded as artifacts

---

## Next Steps After Successful Push

1. ✅ Verify all files are on GitHub
2. ✅ Check that CI/CD pipeline runs successfully
3. ✅ Set up branch protection rules
4. ✅ Invite collaborators (if team project)
5. ✅ Create your first issue for next feature
6. ✅ Continue with Phase 4: Calculation Engine

---

## Need Help?

If you encounter any issues:

1. Check this guide's troubleshooting section
2. Review the full GitHub setup guide: `GITHUB_SETUP_GUIDE.md`
3. Check GitHub's documentation: https://docs.github.com/en/get-started

---

## Summary of Commands (Copy-Paste Ready)

Once you have your repository URL, name, and email ready:

```bash
# Navigate to project
cd /Users/mauricioeduardorangelgranados/Desktop/BoBathon_TestMastersMERG

# Configure git (replace with your info)
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Initialize and commit
git init
git add .
git commit -m "Initial commit: Testing Estimation Tool"

# Add remote (replace YOUR_USERNAME and REPO_NAME)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Push to GitHub
git branch -M main
git push -u origin main

# Create develop branch
git checkout -b develop
git push -u origin develop
git checkout main

echo "✅ Successfully pushed to GitHub!"
```

---

**Ready to push? Follow the steps above and your code will be on GitHub! 🚀**