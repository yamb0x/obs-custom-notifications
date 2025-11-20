# OBS Keystroke Overlay - Project Context

## What This Is

Simple Python daemon + HTML overlay for OBS Studio. Shows keyboard shortcuts and teaching notes in real-time.

**Stack:**
- Python 3.13 (websockets, keyboard, pyyaml, pystray, pillow)
- HTML/CSS/JS overlay (no dependencies)
- YAML config
- System tray integration with auto-start support

## Current State

**Working:**
- Keyboard capture with smart filtering
- Combo-only mode (CTRL+X, SHIFT+R)
- Whitelist for special keys ([, -, =)
- Exclusion list (ctrl+c, alt+tab)
- Note triggering (notes suppress keystrokes)
- Animated overlay
- System tray icon with pause/resume controls
- Auto-start with Windows via Task Scheduler

**Next:**
- Font integration
- Theme presets
- Animation improvements

## Files

- `hotkey_daemon.py` - Keyboard capture daemon with system tray integration
- `overlay.html` - OBS browser source
- `lessons.yml` - Config file
- `run_daemon.bat` - Launcher (console mode, needs admin)
- `run_daemon_silent.vbs` - Silent launcher (background mode)
- `setup_autostart.bat` - Configure auto-start with Windows
- `remove_autostart.bat` - Remove auto-start configuration

## Quick Start

**First time setup:**
1. Install dependencies: `pip install -r requirements.txt`
2. Test manually: Right-click `run_daemon.bat` → Run as administrator
3. Configure auto-start: Right-click `setup_autostart.bat` → Run as administrator
4. System tray icon appears - right-click to pause/resume or quit

**System tray controls:**
- Left-click or right-click → Menu opens
- Pause/Resume → Temporarily disable keyboard capture
- Quit → Stop daemon completely

**To remove auto-start:**
- Right-click `remove_autostart.bat` → Run as administrator

## Making Changes

**Config (lessons.yml):** Edit YAML → restart daemon (right-click tray icon → Quit → relaunch)
**Visual (overlay.html):** Edit CSS → refresh OBS browser source
**Logic (hotkey_daemon.py):** Edit Python → restart daemon

## Rules

**Don't change:**
- WebSocket port (8765) - hardcoded in both files
- YAML schema - needs migration

**Always test:**
- `py -m py_compile hotkey_daemon.py`
- `py test_config.py`
- Manual test in OBS

## Config Examples

```yaml
# Change color
theme:
  accent: "#E91E63"

# Add note
notes:
  "ctrl+5": "New note"

# Whitelist key
display:
  whitelist_keys:
    - ","

# Exclude combo
display:
  exclude_combos:
    - "ctrl+s"
```

See `PROJECT.md` for full overview.
