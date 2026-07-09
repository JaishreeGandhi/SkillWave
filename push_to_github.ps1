# SkillWave - One-Click GitHub Importer & Pusher (PowerShell)
$ErrorActionPreference = "Stop"

Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "     SkillWave - One-Click GitHub Importer / Pusher" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

# 1. Check Git
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "[ERROR] Git is not installed or not in PATH." -ForegroundColor Red
    Write-Host "Please install Git from https://git-scm.com/" -ForegroundColor Yellow
    Read-Host "Press ENTER to exit"
    exit 1
}

# 2. Initialize Git repo if needed
if (-not (Test-Path ".git")) {
    Write-Host "[INFO] Initializing new Git repository..." -ForegroundColor Green
    git init
} else {
    Write-Host "[INFO] Git repository detected." -ForegroundColor Green
}

git branch -M main 2>$null

# 3. Check git user
$gitUser = (git config user.name 2>$null)
if ([string]::IsNullOrWhiteSpace($gitUser)) {
    Write-Host "[NOTICE] Git user.name is not configured." -ForegroundColor Yellow
    $gitName = Read-Host "Enter your Name for Git commits"
    $gitEmail = Read-Host "Enter your Email for Git commits"
    git config user.name $gitName
    git config user.email $gitEmail
}

# 4. Check remote origin
$currentRemote = (git remote get-url origin 2>$null)
if ([string]::IsNullOrWhiteSpace($currentRemote)) {
    Write-Host "[INFO] No GitHub remote repository configured yet." -ForegroundColor Yellow

    # Check for GitHub CLI
    if (Get-Command gh -ErrorAction SilentlyContinue) {
        Write-Host "[INFO] GitHub CLI (gh) detected!" -ForegroundColor Cyan
        $useGh = Read-Host "Create and push to a new GitHub repo automatically using GitHub CLI? (Y/N) [Y]"
        if ([string]::IsNullOrWhiteSpace($useGh) -or $useGh -eq "Y") {
            Write-Host "[INFO] Creating repository on GitHub..." -ForegroundColor Cyan
            gh repo create SkillWave --public --source=. --remote=origin --push
            if ($LASTEXITCODE -eq 0) {
                Write-Host "`nSuccessfully created and imported to GitHub!" -ForegroundColor Green
                Read-Host "Press ENTER to exit"
                exit 0
            }
        }
    }

    $repoUrl = Read-Host "Enter your GitHub Repository URL (e.g., https://github.com/username/SkillWave.git)"
    if ([string]::IsNullOrWhiteSpace($repoUrl)) {
        Write-Host "[ERROR] No repository URL provided. Aborting." -ForegroundColor Red
        exit 1
    }
    git remote add origin $repoUrl
    Write-Host "[INFO] Remote origin set to $repoUrl" -ForegroundColor Green
} else {
    Write-Host "[INFO] Current GitHub Remote: $currentRemote" -ForegroundColor Cyan
    $newRemote = Read-Host "Press ENTER to keep this URL, or paste a new GitHub repo URL to change it"
    if (-not [string]::IsNullOrWhiteSpace($newRemote)) {
        git remote set-url origin $newRemote
        Write-Host "[INFO] Remote origin updated to $newRemote" -ForegroundColor Green
    }
}

# 5. Stage files
Write-Host "`n[INFO] Staging project files (respecting .gitignore)..." -ForegroundColor Cyan
git add .

# 6. Commit
$defaultMsg = "Initial commit: SkillWave AI Job Intelligence Platform"
$userMsg = Read-Host "Enter commit message (Press ENTER for default: '$defaultMsg')"
if ([string]::IsNullOrWhiteSpace($userMsg)) {
    $commitMsg = $defaultMsg
} else {
    $commitMsg = $userMsg
}

Write-Host "[INFO] Committing changes..." -ForegroundColor Cyan
git commit -m $commitMsg

# 7. Push
Write-Host "`n[INFO] Pushing project to GitHub (branch: main)..." -ForegroundColor Cyan
git push -u origin main

if ($LASTEXITCODE -ne 0) {
    Write-Host "`n[WARNING] Direct push failed. Attempting git pull --rebase if remote has existing commits..." -ForegroundColor Yellow
    $pullOpt = Read-Host "Would you like to pull remote changes and retry push? (Y/N) [Y]"
    if ([string]::IsNullOrWhiteSpace($pullOpt) -or $pullOpt -eq "Y") {
        git pull origin main --rebase --allow-unrelated-histories
        git push -u origin main
    }
}

Write-Host "`n========================================================" -ForegroundColor Green
Write-Host "         Successfully imported to GitHub!               " -ForegroundColor Green
Write-Host "========================================================" -ForegroundColor Green
Read-Host "Press ENTER to exit"
