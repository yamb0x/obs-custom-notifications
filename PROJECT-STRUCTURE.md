# OBS Keystroke Overlay - Project Structure

**Version**: 2.0
**Last Updated**: 2025-01-19

---

## Directory Tree

```
obs-ys-notifications/
│
├── Core Application Files
│   ├── hotkey_daemon.py          # Main Python daemon (v2.0)
│   ├── overlay.html              # OBS browser overlay
│   └── lessons.yml               # Configuration file
│
├── Launcher Scripts
│   ├── run_daemon.bat            # Manual launcher (console mode, needs admin)
│   ├── run_daemon_silent.vbs     # Silent launcher (v2.0, auto-detects Python)
│   ├── setup_autostart.bat       # Auto-start configuration (needs admin)
│   ├── remove_autostart.bat      # Auto-start removal (needs admin)
│   └── diagnose_autostart.bat    # Diagnostic tool (needs admin)
│
├── Utilities
│   ├── test_config.py            # Config file validator
│   └── requirements.txt          # Python dependencies
│
├── Documentation
│   ├── README.md                 # Main documentation (v2.0)
│   ├── CHANGELOG.md              # v2.0 release notes
│   ├── QUICKSTART-V2.md          # Quick start guide
│   ├── AUTO-START-GUIDE.md       # Auto-start troubleshooting
│   ├── CLAUDE.md                 # Project context for Claude
│   └── PROJECT-STRUCTURE.md      # This file
│
├── Configuration
│   └── .gitignore                # Git ignore rules
│
└── Assets
    └── .claude/
        └── fonts/
            └── SuisseIntl/       # Typography files
```

---

## File Purposes

### Core Application

**`hotkey_daemon.py`** (13.4 KB)
- Main Python daemon with global keyboard hook
- WebSocket server for overlay communication
- System tray integration with pause/resume
- v2.0 features: debouncing, enhanced notes, error handling
- **Usage**: `python hotkey_daemon.py` (needs admin)

**`overlay.html`** (7.1 KB)
- Browser-based overlay for OBS Studio
- WebSocket client connecting to daemon
- Animated keystroke and note display
- CSS classes for note type variants
- **Usage**: Add as OBS Browser Source (1920×1080)

**`lessons.yml`** (2.4 KB)
- YAML configuration file
- Theme colors, display rules, note definitions
- Supports old (dict) and new (list) note formats
- **Usage**: Edit to customize behavior

---

### Launcher Scripts

**`run_daemon.bat`** (350 B)
- Manual launcher with console window
- Shows startup messages and errors
- **Usage**: Right-click → Run as administrator
- **When**: Testing, debugging, seeing console output

**`run_daemon_silent.vbs`** (2.2 KB)
- Silent launcher without console
- Auto-detects Python installation (3 fallback methods)
- Used by Task Scheduler for auto-start
- **Usage**: Double-click or launched by scheduled task
- **When**: Production use, auto-start

**`setup_autostart.bat`** (3.2 KB)
- Creates Task Scheduler entry for auto-start
- Validates Python installation and dependencies
- Tests daemon startup capability
- **Usage**: Right-click → Run as administrator
- **When**: First-time setup or after moving project

**`remove_autostart.bat`** (528 B)
- Removes Task Scheduler entry
- Disables auto-start at login
- **Usage**: Right-click → Run as administrator
- **When**: Disabling auto-start feature

**`diagnose_autostart.bat`** (3.7 KB)
- Comprehensive diagnostic tool
- Checks task, Python, files, dependencies
- Tests daemon startup manually
- **Usage**: Right-click → Run as administrator
- **When**: Troubleshooting auto-start issues

---

### Utilities

**`test_config.py`** (729 B)
- YAML configuration validator
- Checks syntax and structure
- **Usage**: `python test_config.py`
- **When**: After editing lessons.yml

**`requirements.txt`** (77 B)
- Python package dependencies
- **Contents**:
  - websockets>=12.0
  - keyboard>=0.13.5
  - pyyaml>=6.0
  - pystray>=0.19.0
  - pillow>=10.0.0
- **Usage**: `pip install -r requirements.txt`

---

### Documentation

**`README.md`** (9.5 KB)
- Main project documentation
- Installation, configuration, troubleshooting
- v2.0 features and migration guide
- **Audience**: All users

**`CHANGELOG.md`** (5.8 KB)
- Detailed v2.0 release notes
- Technical changes and improvements
- Migration guide from v1.0
- **Audience**: Developers, technical users

**`QUICKSTART-V2.md`** (4.2 KB)
- Quick testing and validation guide
- v2.0 feature highlights
- Figma integration readiness
- **Audience**: Users testing v2.0

**`AUTO-START-GUIDE.md`** (9.9 KB)
- Comprehensive auto-start troubleshooting
- Manual Task Scheduler setup
- Common issues and solutions
- **Audience**: Users with auto-start problems

**`CLAUDE.md`** (2.4 KB)
- Project context for Claude Code
- Current state and next steps
- Quick reference for development
- **Audience**: AI assistant, developers

---

## File Size Summary

```
Total Project Size: ~67 KB (excluding .git and .claude/)

Core Files:       23 KB (34%)
Documentation:    32 KB (48%)
Scripts:          10 KB (15%)
Utilities:        1 KB (2%)
Config:           1 KB (1%)
```

---

## Dependencies

### Python Packages
- **websockets** (15.0.1): WebSocket server
- **keyboard** (0.13.5): Global keyboard hook
- **pyyaml** (6.0.3): YAML config parser
- **pystray** (0.19.5): System tray icon
- **pillow** (12.0.0): Image processing

### Python Version
- **Recommended**: Python 3.13+ (tested with 3.14)
- **Minimum**: Python 3.8+

### System Requirements
- **OS**: Windows 10/11
- **OBS Studio**: 27.0+
- **Privileges**: Administrator (for global keyboard hook)

---

## Git Status

### Tracked Files (Modified in v2.0)
```
M  CLAUDE.md
M  README.md
M  hotkey_daemon.py
M  lessons.yml
M  overlay.html
M  requirements.txt
M  run_daemon.bat
```

### Deleted Files (Cleanup)
```
D  INSTALL_AND_TEST.bat
D  PROJECT.md
D  QUICKSTART.txt
D  install_and_test.ps1
```

### New Files (v2.0)
```
??  AUTO-START-GUIDE.md
??  CHANGELOG.md
??  QUICKSTART-V2.md
??  diagnose_autostart.bat
??  remove_autostart.bat
??  run_daemon_silent.vbs
??  setup_autostart.bat
```

---

## Ignored Files (.gitignore)

```
__pycache__/          # Python bytecode cache
*.py[cod]             # Compiled Python files
*.log                 # Log files
.vscode/              # VS Code settings
.idea/                # PyCharm settings
.DS_Store             # macOS metadata
Thumbs.db             # Windows metadata
venv/, env/           # Virtual environments
```

---

## Usage Workflows

### First-Time Setup
```
1. pip install -r requirements.txt
2. Edit lessons.yml (configure notes)
3. Run run_daemon.bat as admin (test)
4. Run setup_autostart.bat as admin (enable auto-start)
5. Log out and back in (verify)
```

### Development Workflow
```
1. Edit hotkey_daemon.py or overlay.html
2. Test with run_daemon.bat
3. Validate with py -m py_compile hotkey_daemon.py
4. Test in OBS with browser source
5. Document changes in CHANGELOG.md
```

### Troubleshooting Workflow
```
1. Run diagnose_autostart.bat as admin
2. Check output for errors
3. Refer to AUTO-START-GUIDE.md
4. Fix identified issues
5. Re-test with run_daemon.bat
```

---

## Version History

| Version | Date       | Key Changes |
|---------|------------|-------------|
| 2.0     | 2025-01-19 | Debouncing, note types, error handling, auto-start improvements |
| 1.0     | 2024-10-31 | Initial release with basic functionality |

---

## Next Steps (Figma Integration)

**Ready for implementation:**
- Pixel-perfect positioning (1920×1080)
- Note type styling (colors, borders, shadows)
- Position-based layouts (stack, center, top, bottom)
- Custom animations (easing curves from Figma)
- Icon system integration

**Infrastructure in place:**
- ✅ CSS classes for note types
- ✅ Position attributes on elements
- ✅ Duration control system
- ✅ Extensible config structure

---

**Maintainer Notes:**
- Keep documentation in sync with code changes
- Update CHANGELOG.md for each version
- Test auto-start after major changes
- Validate Python 3.14+ compatibility
