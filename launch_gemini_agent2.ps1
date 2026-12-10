# ==============================================================================
# Mahabharat Studio - Dual Gemini Pro Launcher (PowerShell)
# Launches a secondary isolated Antigravity IDE instance for Gemini Pro Account #2
# ==============================================================================

$ProfileDir = "$env:USERPROFILE\.gemini\antigravity-profile-2"
$WorkspaceDir = $PSScriptRoot

Write-Host "====================================================================" -ForegroundColor Cyan
Write-Host " Launching Mahabharat Secondary Gemini Pro Agent (Account #2)" -ForegroundColor Yellow
Write-Host "====================================================================" -ForegroundColor Cyan
Write-Host " Workspace : $WorkspaceDir"
Write-Host " Profile   : $ProfileDir"
Write-Host "====================================================================" -ForegroundColor Cyan

if (-not (Test-Path $ProfileDir)) {
    New-Item -ItemType Directory -Path $ProfileDir -Force | Out-Null
}

$AgyCmd = "C:\Users\dharm\AppData\Local\Programs\Antigravity IDE\bin\antigravity-ide.cmd"

Write-Host "Starting Antigravity with dedicated profile..." -ForegroundColor Green
& $AgyCmd -n --user-data-dir "$ProfileDir" "$WorkspaceDir"

Write-Host "`n[DONE] Secondary Antigravity window launched!" -ForegroundColor Green
Write-Host "In the new window:"
Write-Host "  1. Sign in with your 2nd Google Pro account."
Write-Host "  2. You are now running Gemini Agent #2 (Production QA Specialist)."
Write-Host "  3. Both windows share the same project and live Agent Mesh!`n"
