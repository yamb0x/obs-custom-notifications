@echo off
REM Change to the directory where this batch file is located
cd /d "%~dp0"

echo.
echo ============================================
echo   OBS Hotkey Daemon Launcher
echo ============================================
echo.
echo Starting Python hotkey daemon...
echo Make sure you run this as ADMINISTRATOR!
echo.

py hotkey_daemon.py

pause
