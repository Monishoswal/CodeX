# ========================================================
# Run Codex Luxury Showcase / AI Common Demo
# ========================================================

Write-Host "Opening CodeX Luxury Showcase in your default browser..." -ForegroundColor Cyan

$showcasePath = Join-Path $PSScriptRoot "..\..\showcase\index.html"
$showcasePath = [System.IO.Path]::GetFullPath($showcasePath)

if (Test-Path $showcasePath) {
    Start-Process $showcasePath
    Write-Host "Opened: $showcasePath" -ForegroundColor Green
} else {
    Write-Host "File not found at: $showcasePath" -ForegroundColor Red
}

Write-Host "`nTo preview with live local server:" -ForegroundColor Yellow
Write-Host "1. Full App & Showcase: cd codex_platform\apps\web ; npm run dev" -ForegroundColor Gray
Write-Host "   Then open: http://localhost:5173/showcase.html or http://localhost:5173/demo.html" -ForegroundColor Gray
Write-Host "2. Standalone server:  python -m http.server 3000 --directory showcase" -ForegroundColor Gray
Write-Host "   Then open: http://localhost:3000" -ForegroundColor Gray
