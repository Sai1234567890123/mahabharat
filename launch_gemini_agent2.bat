@echo off
REM ==============================================================================
REM Mahabharat Studio - Dual Gemini Pro Launcher
REM Launches secondary isolated Antigravity IDE instance for Gemini Pro Account #2
REM ==============================================================================

set PROFILE_DIR=%USERPROFILE%\.gemini\antigravity-profile-2
set WORKSPACE_DIR=%~dp0
set AGY_EXE="C:\Users\dharm\AppData\Local\Programs\Antigravity IDE\Antigravity IDE.exe"

echo ====================================================================
echo  Launching Mahabharat Secondary Gemini Pro Agent (Account #2)
echo ====================================================================
echo  Workspace : %WORKSPACE_DIR%
echo  Profile   : %PROFILE_DIR%
echo ====================================================================

if not exist "%PROFILE_DIR%" mkdir "%PROFILE_DIR%"

if exist "%PROFILE_DIR%\code.lock" del /f /q "%PROFILE_DIR%\code.lock"

echo Starting Antigravity GUI with dedicated profile...
start "" %AGY_EXE% --user-data-dir "%PROFILE_DIR%" "%WORKSPACE_DIR%"

echo.
echo [DONE] Secondary Antigravity window launched!
echo In the new window:
echo   1. Sign in with your 2nd Google Pro account.
echo   2. You are now running Gemini Agent #2 (Production QA Specialist).
echo   3. Both windows share the same project and live Agent Mesh!
