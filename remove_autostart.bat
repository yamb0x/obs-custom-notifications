@echo off
REM ============================================
REM OBS Hotkey Daemon - Remove Auto-Start
REM ============================================

echo.
echo ============================================
echo   Remove Auto-Start
echo ============================================
echo.

schtasks /delete /tn "OBS Hotkey Daemon" /f

if %errorlevel% equ 0 (
    echo ✓ Auto-start removed successfully.
) else (
    echo ✗ Failed to remove auto-start.
    echo The task may not exist or you need admin rights.
)

echo.
pause
