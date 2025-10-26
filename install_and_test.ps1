# OBS Keystroke Overlay - Installation & Test Script
# Run this in PowerShell: .\install_and_test.ps1

Write-Host "`n================================================================" -ForegroundColor Cyan
Write-Host "    OBS Keystroke Overlay - Installation & Test               " -ForegroundColor Cyan
Write-Host "================================================================`n" -ForegroundColor Cyan

$ErrorCount = 0

# Check 1: Python Installation
Write-Host "[*] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = py --version 2>&1
    Write-Host "  [OK] Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  [FAIL] Python not found! Please install Python 3.8+ from python.org" -ForegroundColor Red
    $ErrorCount++
}

# Check 2: Required Files
Write-Host "`n[*] Checking required files..." -ForegroundColor Yellow
$requiredFiles = @(
    "hotkey_daemon.py",
    "overlay.html",
    "lessons.yml",
    "requirements.txt",
    "run_daemon.bat"
)

foreach ($file in $requiredFiles) {
    if (Test-Path $file) {
        Write-Host "  [OK] $file" -ForegroundColor Green
    } else {
        Write-Host "  [FAIL] $file missing!" -ForegroundColor Red
        $ErrorCount++
    }
}

# Check 3: Install Dependencies
Write-Host "`n[*] Installing Python dependencies..." -ForegroundColor Yellow
try {
    Write-Host "  Installing websockets, keyboard, pyyaml..." -ForegroundColor Gray
    $installOutput = py -m pip install -r requirements.txt 2>&1

    if ($LASTEXITCODE -eq 0) {
        Write-Host "  [OK] Dependencies installed successfully" -ForegroundColor Green
    } else {
        Write-Host "  [WARN] Installation completed with warnings" -ForegroundColor Yellow
        Write-Host "     Last output: $($installOutput[-3..-1] -join "`n     ")" -ForegroundColor Gray
    }
} catch {
    Write-Host "  [FAIL] Failed to install dependencies!" -ForegroundColor Red
    Write-Host "     Error: $_" -ForegroundColor Red
    $ErrorCount++
}

# Check 4: Verify Imports
Write-Host "`n[*] Testing Python imports..." -ForegroundColor Yellow
$testScript = @"
import sys
try:
    import websockets
    print('websockets: OK')
except ImportError as e:
    print(f'websockets: FAILED - {e}')
    sys.exit(1)

try:
    import keyboard
    print('keyboard: OK')
except ImportError as e:
    print(f'keyboard: FAILED - {e}')
    sys.exit(1)

try:
    import yaml
    print('yaml: OK')
except ImportError as e:
    print(f'yaml: FAILED - {e}')
    sys.exit(1)

print('All imports successful!')
"@

try {
    $testResult = py -c $testScript 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  [OK] All Python modules imported successfully" -ForegroundColor Green
        $testResult | ForEach-Object { Write-Host "     $_" -ForegroundColor Gray }
    } else {
        Write-Host "  [FAIL] Import test failed!" -ForegroundColor Red
        $testResult | ForEach-Object { Write-Host "     $_" -ForegroundColor Red }
        $ErrorCount++
    }
} catch {
    Write-Host "  [FAIL] Failed to run import test!" -ForegroundColor Red
    Write-Host "     Error: $_" -ForegroundColor Red
    $ErrorCount++
}

# Check 5: Validate Config
Write-Host "`n[*] Validating lessons.yml configuration..." -ForegroundColor Yellow
try {
    $validateResult = py test_config.py 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  [OK] Configuration valid" -ForegroundColor Green
        $validateResult | ForEach-Object { Write-Host "     $_" -ForegroundColor Gray }
    } else {
        Write-Host "  [FAIL] Configuration validation failed!" -ForegroundColor Red
        $validateResult | ForEach-Object { Write-Host "     $_" -ForegroundColor Red }
        $ErrorCount++
    }
} catch {
    Write-Host "  [FAIL] Failed to validate configuration!" -ForegroundColor Red
    Write-Host "     Error: $_" -ForegroundColor Red
    $ErrorCount++
}

# Check 6: HTML Overlay
Write-Host "`n[*] Checking HTML overlay..." -ForegroundColor Yellow
if (Test-Path "overlay.html") {
    $htmlContent = Get-Content "overlay.html" -Raw
    if ($htmlContent -match "WebSocket" -and $htmlContent -match "127.0.0.1:8765") {
        Write-Host "  [OK] overlay.html structure valid" -ForegroundColor Green
        Write-Host "     WebSocket connection configured to 127.0.0.1:8765" -ForegroundColor Gray
    } else {
        Write-Host "  [WARN] overlay.html may be incomplete" -ForegroundColor Yellow
        $ErrorCount++
    }
}

# Summary
Write-Host "`n================================================================" -ForegroundColor Cyan
if ($ErrorCount -eq 0) {
    Write-Host "  [SUCCESS] ALL CHECKS PASSED - READY TO USE!                  " -ForegroundColor Green
    Write-Host "================================================================`n" -ForegroundColor Cyan

    Write-Host "NEXT STEPS:" -ForegroundColor Yellow
    Write-Host "   1. Right-click 'run_daemon.bat' -> Run as administrator" -ForegroundColor White
    Write-Host "   2. In OBS: Add Browser Source -> Local file -> overlay.html" -ForegroundColor White
    Write-Host "   3. Set size to 1920x1080, uncheck 'Shutdown when not visible'" -ForegroundColor White
    Write-Host "   4. Press CTRL+1 to test!" -ForegroundColor White
} else {
    Write-Host "  [FAILED] $ErrorCount ERROR(S) FOUND - NEEDS ATTENTION        " -ForegroundColor Red
    Write-Host "================================================================`n" -ForegroundColor Cyan

    Write-Host "Please fix the errors above before continuing." -ForegroundColor Red
}

Write-Host ""
