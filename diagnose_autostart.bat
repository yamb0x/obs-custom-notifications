@echo off
REM ============================================
REM Auto-Start Diagnostic Tool
REM ============================================

echo.
echo ============================================
echo   OBS Hotkey Daemon - Auto-Start Diagnostic
echo ============================================
echo.

REM Check if running as admin
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Not running as Administrator
    echo     Right-click this file and "Run as administrator"
    echo.
    pause
    exit /b 1
)

echo [1] Checking Task Scheduler entry...
echo.

schtasks /query /tn "OBS Hotkey Daemon" >nul 2>&1
if %errorlevel% equ 0 (
    echo    [✓] Task exists
    echo.
    echo    Task details:
    schtasks /query /tn "OBS Hotkey Daemon" /fo LIST /v | findstr /C:"Task To Run" /C:"Status" /C:"Next Run Time" /C:"Last Run Time"
) else (
    echo    [✗] Task does NOT exist
    echo        You need to run setup_autostart.bat
)

echo.
echo [2] Checking Python installation...
echo.

where python >nul 2>&1
if %errorlevel% equ 0 (
    echo    [✓] python.exe found in PATH
    python --version
) else (
    echo    [✗] python.exe NOT in PATH
)

echo.

where pythonw >nul 2>&1
if %errorlevel% equ 0 (
    echo    [✓] pythonw.exe found in PATH
    for /f "delims=" %%i in ('where pythonw') do echo        Location: %%i
) else (
    echo    [✗] pythonw.exe NOT in PATH
    echo        This is needed for silent background execution
)

echo.

where py >nul 2>&1
if %errorlevel% equ 0 (
    echo    [✓] py launcher found
    py --version
) else (
    echo    [✗] py launcher NOT found
)

echo.
echo [3] Checking files...
echo.

set "SCRIPT_DIR=%~dp0"

if exist "%SCRIPT_DIR%hotkey_daemon.py" (
    echo    [✓] hotkey_daemon.py exists
) else (
    echo    [✗] hotkey_daemon.py NOT FOUND
)

if exist "%SCRIPT_DIR%run_daemon_silent.vbs" (
    echo    [✓] run_daemon_silent.vbs exists
) else (
    echo    [✗] run_daemon_silent.vbs NOT FOUND
)

if exist "%SCRIPT_DIR%lessons.yml" (
    echo    [✓] lessons.yml exists
) else (
    echo    [✗] lessons.yml NOT FOUND
)

echo.
echo [4] Checking dependencies...
echo.

python -c "import websockets" 2>nul
if %errorlevel% equ 0 (
    echo    [✓] websockets installed
) else (
    echo    [✗] websockets NOT installed
)

python -c "import keyboard" 2>nul
if %errorlevel% equ 0 (
    echo    [✓] keyboard installed
) else (
    echo    [✗] keyboard NOT installed
)

python -c "import yaml" 2>nul
if %errorlevel% equ 0 (
    echo    [✓] pyyaml installed
) else (
    echo    [✗] pyyaml NOT installed
)

python -c "import pystray" 2>nul
if %errorlevel% equ 0 (
    echo    [✓] pystray installed
) else (
    echo    [✗] pystray NOT installed
)

echo.
echo [5] Testing daemon startup (manual)...
echo.

echo    Starting daemon for 3 seconds...
start /b pythonw.exe "%SCRIPT_DIR%hotkey_daemon.py"
timeout /t 3 /nobreak >nul

tasklist /fi "imagename eq pythonw.exe" | find "pythonw.exe" >nul
if %errorlevel% equ 0 (
    echo    [✓] Daemon is running (found pythonw.exe process)
    echo.
    echo    Stopping test daemon...
    taskkill /f /im pythonw.exe >nul 2>&1
) else (
    echo    [✗] Daemon failed to start
    echo        Check Python dependencies or run manually to see errors
)

echo.
echo ============================================
echo   Diagnostic Complete
echo ============================================
echo.

echo Recommendations:
echo.
echo 1. If Task doesn't exist: Run setup_autostart.bat as admin
echo 2. If pythonw.exe missing: Reinstall Python with "Add to PATH"
echo 3. If dependencies missing: Run "pip install -r requirements.txt"
echo 4. To manually test: Run run_daemon.bat as admin (shows console)
echo.

pause
