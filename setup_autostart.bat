@echo off
REM ============================================
REM OBS Hotkey Daemon - Auto-Start Setup v2.0
REM ============================================
REM
REM This script sets up the daemon to auto-start
REM with Windows using Task Scheduler (runs as admin)
REM

echo.
echo ============================================
echo   Auto-Start Setup for OBS Hotkey Daemon
echo ============================================
echo.

REM Check if running as admin
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] ERROR: Not running as Administrator
    echo.
    echo     Right-click this file and select "Run as administrator"
    echo.
    pause
    exit /b 1
)

REM Get the current directory
set "SCRIPT_DIR=%~dp0"
set "VBS_PATH=%SCRIPT_DIR%run_daemon_silent.vbs"

REM Verify VBS file exists
if not exist "%VBS_PATH%" (
    echo [!] ERROR: run_daemon_silent.vbs not found!
    echo     Expected location: %VBS_PATH%
    echo.
    pause
    exit /b 1
)

echo [1/3] Creating Task Scheduler entry...
echo.

REM Delete existing task if present
schtasks /query /tn "OBS Hotkey Daemon" >nul 2>&1
if %errorlevel% equ 0 (
    echo     Removing existing task...
    schtasks /delete /tn "OBS Hotkey Daemon" /f >nul
)

REM Create a scheduled task that runs at logon with highest privileges
schtasks /create /tn "OBS Hotkey Daemon" /tr "wscript.exe \"%VBS_PATH%\"" /sc onlogon /rl highest /f

if %errorlevel% neq 0 (
    echo.
    echo [!] FAILED to create scheduled task
    echo     Error code: %errorlevel%
    echo.
    pause
    exit /b 1
)

echo     [✓] Task created successfully
echo.

echo [2/3] Verifying task configuration...
echo.

schtasks /query /tn "OBS Hotkey Daemon" /fo LIST | findstr /C:"Task To Run" /C:"Status"

echo.
echo [3/3] Testing daemon startup...
echo.

REM Test if Python can be found
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo     [!] WARNING: python.exe not found in PATH
    echo         The daemon may not start automatically
    echo         Verify Python installation and PATH
    echo.
) else (
    echo     [✓] Python found in PATH
)

REM Check dependencies
echo.
echo     Checking Python dependencies...
python -c "import websockets, keyboard, yaml, pystray" >nul 2>&1
if %errorlevel% neq 0 (
    echo     [!] WARNING: Missing Python dependencies
    echo         Run: pip install -r requirements.txt
    echo.
) else (
    echo     [✓] All dependencies installed
)

echo.
echo ============================================
echo   Setup Complete!
echo ============================================
echo.
echo [✓] Auto-start has been configured successfully
echo.
echo The daemon will start automatically when you log in.
echo It will run silently in the background with a system tray icon.
echo.
echo Next steps:
echo   1. Log out and log back in (or restart)
echo   2. Look for keyboard icon in system tray
echo   3. Right-click tray icon to pause/resume or quit
echo.
echo To manage the task:
echo   - Open Task Scheduler (taskschd.msc)
echo   - Navigate to Task Scheduler Library
echo   - Find "OBS Hotkey Daemon"
echo   - Right-click to disable, run, or delete
echo.
echo To remove auto-start:
echo   - Run remove_autostart.bat as administrator
echo.

pause
