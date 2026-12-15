# scripts/clean_install_check.ps1
# Reproduces clean install behavior and validates declared dependencies

$ErrorActionPreference = "Continue"
$rootDir = Split-Path -Parent $PSScriptRoot
Set-Location $rootDir

Write-Host "=============================================" -ForegroundColor Cyan
Write-Host "  CodeX Clean Install & Dependency Audit     " -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan

$cleanVenv = Join-Path $rootDir ".clean_venv"

if (-not (Test-Path $cleanVenv)) {
    Write-Host "[1/3] Creating fresh isolated virtual environment (.clean_venv)..." -ForegroundColor Yellow
    python -m venv $cleanVenv
}

$cleanPython = Join-Path $cleanVenv "Scripts\python.exe"
if (-not (Test-Path $cleanPython)) {
    Write-Error "Clean venv python not found at $cleanPython"
    exit 1
}

Write-Host "[2/3] Checking undeclared dependency imports in clean environment..." -ForegroundColor Yellow
$install = & $cleanPython -m pip install --disable-pip-version-check --quiet -e ".[dev]"
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to install declared Python dependencies into .clean_venv."
    exit 1
}
$missing = @()

& $cleanPython -c "import jwt" 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    $missing += "PyJWT (imported by apps/api/auth.py but absent from pyproject.toml / requirements.txt)"
}

& $cleanPython -c "import dotenv" 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    $missing += "python-dotenv (imported by engine/compiler/providers.py but absent from pyproject.toml / requirements.txt)"
}

if ($missing.Count -gt 0) {
    Write-Host "`n[FAIL: Finding 4 Reproduced] Undeclared dependencies missing in clean install:" -ForegroundColor Red
    foreach ($m in $missing) {
        Write-Host "  * $m" -ForegroundColor Red
    }
} else {
    Write-Host "[PASS] All scanned imports resolve in clean environment." -ForegroundColor Green
}

Write-Host "`n[3/3] Executing test suite against clean install..." -ForegroundColor Yellow
& $cleanPython -m pytest --continue-on-collection-errors
$testExit = $LASTEXITCODE

Write-Host "`nClean install check exited with code: $testExit" -ForegroundColor $(if ($testExit -eq 0 -and $missing.Count -eq 0) { "Green" } else { "Red" })
if ($missing.Count -gt 0 -or $testExit -ne 0) {
    exit 1
}
exit 0
