# OBS Keystroke Overlay - Project Context

## What This Is

Simple Python daemon + HTML overlay for OBS Studio. Shows keyboard shortcuts and teaching notes in real-time.

**Stack:**
- Python 3.13 (websockets, keyboard, pyyaml)
- HTML/CSS/JS overlay (no dependencies)
- YAML config

## Current State

**Working:**
- Keyboard capture with smart filtering
- Combo-only mode (CTRL+X, SHIFT+R)
- Whitelist for special keys ([, -, =)
- Exclusion list (ctrl+c, alt+tab)
- Note triggering (notes suppress keystrokes)
- Animated overlay

**Next:**
- Font integration
- Theme presets
- Animation improvements

## Files

- `hotkey_daemon.py` - Keyboard capture daemon
- `overlay.html` - OBS browser source
- `lessons.yml` - Config file
- `run_daemon.bat` - Launcher (needs admin)

## Making Changes

**Config (lessons.yml):** Edit YAML → restart daemon
**Visual (overlay.html):** Edit CSS → refresh OBS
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
