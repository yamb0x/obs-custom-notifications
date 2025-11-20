# Auto-Start System - Complete Guide

## How Auto-Start Works on Your Machine

### System Architecture

```
Windows Login
    ↓
Task Scheduler triggers "OBS Hotkey Daemon" task
    ↓
Task runs: wscript.exe "run_daemon_silent.vbs"
    ↓
VBS script finds Python installation (pythonw.exe or python.exe)
    ↓
VBS launches: pythonw.exe hotkey_daemon.py (hidden, no console)
    ↓
Daemon starts WebSocket server and keyboard monitoring
    ↓
System tray icon appears (keyboard icon)
```

### Components

1. **Task Scheduler Entry**: "OBS Hotkey Daemon"
   - Trigger: At user logon
   - Privilege: Run with highest privileges (admin)
   - Action: Launch VBS script

2. **VBS Launcher**: `run_daemon_silent.vbs`
   - Finds Python installation automatically
   - Runs daemon without showing console window
   - Handles errors if Python not found

3. **Python Daemon**: `hotkey_daemon.py`
   - Captures keyboard events globally
   - Displays system tray icon
   - Broadcasts to WebSocket clients

---

## Quick Troubleshooting

### Step 1: Run Diagnostic Tool

```bash
# Right-click and "Run as administrator"
diagnose_autostart.bat
```

This will check:
- ✓ Task Scheduler entry exists
- ✓ Python is in PATH
- ✓ Required files present
- ✓ Dependencies installed
- ✓ Daemon can start

### Step 2: Interpret Results

**If task doesn't exist:**
```
[✗] Task does NOT exist
```
→ **Fix**: Run `setup_autostart.bat` as administrator

**If Python not in PATH:**
```
[✗] pythonw.exe NOT in PATH
```
→ **Fix**: Reinstall Python with "Add Python to PATH" checked

**If dependencies missing:**
```
[✗] websockets NOT installed
```
→ **Fix**: Run `pip install -r requirements.txt`

---

## Manual Setup (Step-by-Step)

### Option 1: Automated Setup (Recommended)

1. **Right-click** `setup_autostart.bat`
2. Select **"Run as administrator"**
3. Wait for success message
4. **Log out and log back in** (or restart)
5. Look for keyboard icon in system tray

### Option 2: Manual Task Scheduler Setup

If the batch script fails, create the task manually:

1. Press **Win+R**, type `taskschd.msc`, press Enter
2. Click **"Create Task"** (right sidebar)
3. **General tab**:
   - Name: `OBS Hotkey Daemon`
   - Check: **"Run with highest privileges"**
   - Check: **"Run whether user is logged on or not"**
4. **Triggers tab**:
   - Click **"New"**
   - Begin the task: **"At log on"**
   - Specific user: [Your username]
   - Click **OK**
5. **Actions tab**:
   - Click **"New"**
   - Action: **"Start a program"**
   - Program/script: `wscript.exe`
   - Add arguments: `"D:\Yambo Studio Dropbox\AI\vibe_coding\obs-ys-notifications\run_daemon_silent.vbs"`
   - Click **OK**
6. **Conditions tab**:
   - Uncheck: **"Start the task only if the computer is on AC power"**
7. **Settings tab**:
   - Check: **"Allow task to be run on demand"**
   - Check: **"Run task as soon as possible after a scheduled start is missed"**
   - Uncheck: **"Stop the task if it runs longer than"**
8. Click **OK** to save

---

## Common Issues & Fixes

### Issue 1: Task exists but daemon not running

**Symptom**: No system tray icon after login

**Diagnosis**:
```bash
# Check task status
schtasks /query /tn "OBS Hotkey Daemon" /fo LIST
```

**Possible causes**:

1. **Python not in PATH**
   ```
   Fix: Add Python to system PATH
   - Open: System Properties → Environment Variables
   - Edit "Path" variable
   - Add: C:\Users\YourUser\AppData\Local\Programs\Python\Python313
   - Add: C:\Users\YourUser\AppData\Local\Programs\Python\Python313\Scripts
   - Restart computer
   ```

2. **Missing dependencies**
   ```bash
   Fix: Install dependencies
   pip install -r requirements.txt
   ```

3. **VBS script can't find Python**
   ```
   Fix: Check VBS script uses correct Python finder
   - Already fixed in v2.0 run_daemon_silent.vbs
   - Re-run setup_autostart.bat to update
   ```

### Issue 2: Daemon crashes on startup

**Symptom**: Tray icon appears briefly then disappears

**Diagnosis**:
```bash
# Run daemon manually to see errors
python hotkey_daemon.py
```

**Common errors**:

1. **Config file error**
   ```
   Error: lessons.yml not found
   Fix: Ensure lessons.yml is in same folder as hotkey_daemon.py
   ```

2. **Port already in use**
   ```
   Error: Port 8765 already in use
   Fix: Kill existing daemon process
   taskkill /f /im pythonw.exe
   ```

3. **Import errors**
   ```
   ModuleNotFoundError: No module named 'websockets'
   Fix: pip install websockets keyboard pyyaml pystray pillow
   ```

### Issue 3: Task runs but no admin privileges

**Symptom**: Keystrokes not captured (works manually with admin)

**Fix**:
1. Open Task Scheduler
2. Find "OBS Hotkey Daemon" task
3. Right-click → **Properties**
4. General tab → Check **"Run with highest privileges"**
5. Click OK
6. Test: Right-click task → **Run**

### Issue 4: Multiple daemon instances running

**Symptom**: Duplicate tray icons or erratic behavior

**Diagnosis**:
```bash
# Check running Python processes
tasklist /fi "imagename eq pythonw.exe"
tasklist /fi "imagename eq python.exe"
```

**Fix**:
```bash
# Kill all Python processes
taskkill /f /im pythonw.exe
taskkill /f /im python.exe

# Restart daemon
# Right-click run_daemon.bat → Run as administrator
```

---

## Verifying Auto-Start Works

### Test Sequence

1. **Setup auto-start**
   ```bash
   # Right-click → Run as administrator
   setup_autostart.bat
   ```

2. **Log out and back in**
   - Press **Win+L** → Sign out
   - Log back in

3. **Check system tray**
   - Look for keyboard icon (green keyboard with white keys)
   - If hidden: Click **^** arrow in system tray

4. **Test functionality**
   - Press **CTRL+X** → Should appear in OBS overlay (if connected)
   - Right-click tray icon → Should show Pause/Quit menu

5. **Test pause/resume**
   - Right-click icon → **Pause**
   - Press keys → Nothing shown
   - Right-click icon → **Resume**
   - Press keys → Shows again

### Verify Task Configuration

```bash
# View task details
schtasks /query /tn "OBS Hotkey Daemon" /fo LIST /v
```

**Expected output**:
```
TaskName:        \OBS Hotkey Daemon
Status:          Ready
Logon Mode:      Interactive only
Run As User:     [Your username]
Task To Run:     wscript.exe "D:\...\run_daemon_silent.vbs"
```

---

## Disabling Auto-Start

### Method 1: Run removal script

```bash
# Right-click → Run as administrator
remove_autostart.bat
```

### Method 2: Task Scheduler GUI

1. Press **Win+R**, type `taskschd.msc`, press Enter
2. Find **"OBS Hotkey Daemon"** in Task Scheduler Library
3. Right-click → **Disable** (to pause) or **Delete** (to remove)

### Method 3: Command line

```bash
# Disable
schtasks /change /tn "OBS Hotkey Daemon" /disable

# Enable
schtasks /change /tn "OBS Hotkey Daemon" /enable

# Delete
schtasks /delete /tn "OBS Hotkey Daemon" /f
```

---

## Advanced Configuration

### Change Python executable

Edit `run_daemon_silent.vbs` line 19-31 to prioritize different Python:

```vb
' Force specific Python version
pythonExe = "C:\Python313\pythonw.exe"
```

### Run with logging

To debug startup issues, temporarily use console version:

1. Edit Task Scheduler task
2. Change action to: `cmd.exe /c "cd /d D:\...\obs-ys-notifications && python hotkey_daemon.py"`
3. This will show console window with errors

### Delay startup

If daemon starts before OBS, add delay:

1. Task Scheduler → Properties → Triggers
2. Edit trigger → **Delay task for**: 30 seconds

---

## File Locations Reference

```
D:\Yambo Studio Dropbox\AI\vibe_coding\obs-ys-notifications\
├── hotkey_daemon.py           # Main daemon (v2.0)
├── run_daemon_silent.vbs      # Silent launcher (v2.0, improved)
├── setup_autostart.bat        # Auto-start setup (v2.0, improved)
├── remove_autostart.bat       # Auto-start removal
├── diagnose_autostart.bat     # Diagnostic tool (NEW)
├── run_daemon.bat             # Manual launcher (console mode)
├── lessons.yml                # Configuration
└── requirements.txt           # Python dependencies
```

---

## What Happens on Startup

### Timeline

```
[0s]   Windows login completed
[0s]   Task Scheduler checks for logon triggers
[0.1s] Found "OBS Hotkey Daemon" task
[0.2s] Launches wscript.exe with admin privileges
[0.3s] VBS script starts execution
[0.4s] VBS searches for Python executable (pythonw.exe)
[0.5s] Python found at: C:\Users\...\AppData\Local\Programs\Python\Python313\pythonw.exe
[0.6s] VBS launches daemon in hidden mode
[0.7s] Python loads hotkey_daemon.py
[0.8s] Config file (lessons.yml) loaded
[0.9s] Keyboard hook registered globally
[1.0s] WebSocket server starts on port 8765
[1.1s] System tray icon created and displayed
[1.2s] Daemon ready, monitoring keyboard
```

### What You Should See

- **System Tray**: Keyboard icon appears (green keyboard)
- **Task Manager**: `pythonw.exe` process running
- **No Console Window**: Runs silently in background
- **OBS Browser Source**: Connects to ws://127.0.0.1:8765

### What You Shouldn't See

- ❌ Console window (black CMD window)
- ❌ Error popups or UAC prompts
- ❌ Duplicate tray icons
- ❌ High CPU usage

---

## Quick Commands Cheat Sheet

```bash
# Check if task exists
schtasks /query /tn "OBS Hotkey Daemon"

# Run task manually
schtasks /run /tn "OBS Hotkey Daemon"

# Check if daemon running
tasklist | findstr pythonw

# Kill daemon
taskkill /f /im pythonw.exe

# View task log (requires admin)
wevtutil qe Microsoft-Windows-TaskScheduler/Operational /f:text | findstr "OBS Hotkey"

# Test VBS script directly
wscript.exe "run_daemon_silent.vbs"
```

---

## Support Checklist

Before asking for help, verify:

- [ ] Task exists in Task Scheduler
- [ ] Python is installed and in PATH
- [ ] Dependencies installed (`pip list`)
- [ ] Config file exists (lessons.yml)
- [ ] No firewall blocking port 8765
- [ ] Running as Administrator
- [ ] No duplicate processes
- [ ] Daemon runs manually (run_daemon.bat)
- [ ] VBS script updated to v2.0
- [ ] Ran diagnose_autostart.bat

---

**Version**: 2.0
**Last Updated**: 2025-01-19
