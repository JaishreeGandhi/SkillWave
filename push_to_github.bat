@echo off
setlocal enabledelayedexpansion
title One-Click GitHub Importer & Pusher - SkillWave

echo ========================================================
echo       SkillWave - One-Click GitHub Importer / Pusher
echo ========================================================
echo.

:: 1. Check if git is installed
where git >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Git is not installed or not in PATH.
    echo Please install Git from https://git-scm.com/ and try again.
    pause
    exit /b 1
)

:: 2. Initialize git repository if not already initialized
if not exist ".git" (
    echo [INFO] Initializing new Git repository...
    git init
    echo.
) else (
    echo [INFO] Git repository detected.
)

:: Ensure default branch is main
git branch -M main 2>nul

:: 3. Check Git user configuration
for /f "tokens=*" %%i in ('git config user.name 2^>nul') do set GIT_USER=%%i
if "!GIT_USER!"=="" (
    echo [NOTICE] Git user.name is not configured.
    set /p GIT_NAME="Enter your Name for Git commits: "
    set /p GIT_EMAIL="Enter your Email for Git commits: "
    git config user.name "!GIT_NAME!"
    git config user.email "!GIT_EMAIL!"
    echo.
)

:: 4. Check or configure remote origin URL
for /f "tokens=*" %%r in ('git remote get-url origin 2^>nul') do set CURRENT_REMOTE=%%r

if "!CURRENT_REMOTE!"=="" (
    echo [INFO] No GitHub remote repository configured yet.
    
    :: Check if GitHub CLI (gh) is installed
    where gh >nul 2>nul
    if !errorlevel! equ 0 (
        echo [INFO] GitHub CLI ^(gh^) detected!
        set /p USE_GH="Create and push to a new GitHub repo automatically using GitHub CLI? (Y/N) [Y]: "
        if /I "!USE_GH!"=="" set USE_GH=Y
        if /I "!USE_GH!"=="Y" (
            echo [INFO] Creating repository on GitHub...
            gh repo create SkillWave --public --source=. --remote=origin --push
            if !errorlevel! equ 0 (
                echo.
                echo ========================================================
                echo    Successfully created and imported to GitHub!
                echo ========================================================
                pause
                exit /b 0
            )
        )
    )
    
    set /p REPO_URL="Enter your GitHub Repository URL (e.g., https://github.com/username/SkillWave.git): "
    if "!REPO_URL!"=="" (
        echo [ERROR] No repository URL provided. Aborting.
        pause
        exit /b 1
    )
    git remote add origin !REPO_URL!
    echo [INFO] Remote origin set to !REPO_URL!
) else (
    echo [INFO] Current GitHub Remote: !CURRENT_REMOTE!
    set /p NEW_REMOTE="Press ENTER to keep this URL, or paste a new GitHub repo URL to change it: "
    if not "!NEW_REMOTE!"=="" (
        git remote set-url origin !NEW_REMOTE!
        echo [INFO] Remote origin updated to !NEW_REMOTE!
    )
)

echo.
echo [INFO] Staging project files (respecting .gitignore)...
git add .

echo.
set COMMIT_MSG=Initial commit: SkillWave AI Job Intelligence Platform
set /p USER_MSG="Enter commit message (Press ENTER for default: '!COMMIT_MSG!'): "
if not "!USER_MSG!"=="" set COMMIT_MSG=!USER_MSG!

echo [INFO] Committing changes...
git commit -m "!COMMIT_MSG!"

echo.
echo [INFO] Pushing project to GitHub (branch: main)...
git push -u origin main

if %errorlevel% neq 0 (
    echo.
    echo [WARNING] Direct push failed. This often happens if the remote GitHub repository
    echo already has a README or LICENSE file.
    set /p PULL_OPT="Would you like to pull remote changes and retry push? (Y/N) [Y]: "
    if /I "!PULL_OPT!"=="" set PULL_OPT=Y
    if /I "!PULL_OPT!"=="Y" (
        git pull origin main --rebase --allow-unrelated-histories
        git push -u origin main
    )
)

echo.
echo ========================================================
echo         Successfully imported to GitHub!
echo ========================================================
pause

