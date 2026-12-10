@echo off
REM ==============================================================================
REM Mahabharat Studio — One-Click Tri-Panel Workspace Launcher
REM Left: Claude Code (CLI) | Center: Antigravity IDE (Gemini 1) | Right: Standalone Antigravity (Gemini 2)
REM ==============================================================================

set WORKSPACE_DIR=C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat
set AGY_IDE="C:\Users\dharm\AppData\Local\Programs\Antigravity IDE\Antigravity IDE.exe"
set AGY_APP="C:\Users\dharm\AppData\Local\Programs\antigravity\Antigravity.exe"

echo ====================================================================
echo  Launching 3-Panel Straight Studio Layout
echo  [ Left: Claude Code ] [ Center: Antigravity IDE ] [ Right: Antigravity ]
echo ====================================================================

REM 1. Launch Claude Code CLI in Windows Terminal
start "" wt.exe -d "%WORKSPACE_DIR%" --title "Claude Code" claude

REM 2. Launch / Focus Antigravity IDE in Center
start "" %AGY_IDE% "%WORKSPACE_DIR%"

REM 3. Launch Standalone Antigravity on Right
start "" %AGY_APP% "%WORKSPACE_DIR%"

echo.
echo Waiting 3 seconds for windows to initialize...
timeout /t 3 /nobreak >nul

echo Snapping all 3 windows to 3-column straight layout...
powershell -ExecutionPolicy Bypass -File "%USERPROFILE%\snap_tri_panel.ps1"

echo.
echo [DONE] Tri-panel studio ready!
