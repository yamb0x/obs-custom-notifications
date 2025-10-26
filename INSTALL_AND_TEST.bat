@echo off
cd /d "%~dp0"
echo.
echo Running installation and test script...
echo.
powershell -ExecutionPolicy Bypass -File "%~dp0install_and_test.ps1"
echo.
pause
