@echo off
REM ==============================================================================
REM Launch Standalone Google Antigravity (App 2) for Gemini Pro Account #2
REM Uses separate AppData (%APPDATA%\antigravity) completely isolated from Antigravity IDE
REM ==============================================================================

set WORKSPACE_DIR=C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat
set AGY_APP="C:\Users\dharm\AppData\Local\Programs\antigravity\Antigravity.exe"

echo ====================================================================
echo  Launching Standalone Google Antigravity (Account #2)
echo ====================================================================
echo  Executable : %AGY_APP%
echo  Workspace  : %WORKSPACE_DIR%
echo ====================================================================

start "" %AGY_APP% "%WORKSPACE_DIR%"

echo [DONE] Standalone Antigravity launched.
echo Sign into your 2nd Google Pro account here — it will NOT affect Antigravity IDE!
