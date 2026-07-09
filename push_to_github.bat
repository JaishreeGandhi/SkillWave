@echo off
setlocal
title One-Click GitHub Push - SkillWave

echo ========================================================
echo          SkillWave - One-Click GitHub Uploader
echo ========================================================
echo.

:: Check if git is installed
where git >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Git is not installed or not in PATH.
    echo Please install Git from https://git-scm.com/ and try again.
    pause
    exit /b 1
)

:: Initialize git repository if not already initialized
if not exist ".git" (
    echo [INFO] Initializing new Git repository...
    git init
    echo.
    set /p REPO_URL="Enter your GitHub Repository URL (e.g., https://github.com/username/SkillWave.git): "
    git remote add origin %REPO_URL%
) else (
    echo [INFO] Git repository already initialized.
)

:: Check remote URL
git remote -v

echo.
echo [INFO] Staging clean project files (ignoring .venv and node_modules via .gitignore)...
git add .

echo.
set COMMIT_MSG=Deploy SkillWave
set /p USER_MSG="Enter commit message (Press ENTER for default: '%COMMIT_MSG%'): "
if not "%USER_MSG%"=="" set COMMIT_MSG=%USER_MSG%

echo [INFO] Committing changes...
git commit -m "%COMMIT_MSG%"

echo.
echo [INFO] Setting branch to main and pushing to GitHub...
git branch -M main
git push -u origin main

echo.
echo ========================================================
echo         Successfully pushed to GitHub!
echo ========================================================
pause
