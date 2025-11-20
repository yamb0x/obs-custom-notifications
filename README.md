# OBS Custom Notifications

Real-time keyboard shortcut and teaching note overlay system for OBS Studio. Displays keystrokes and custom annotations during screen recordings and live streams with pixel-perfect design integration.

## 🎉 Version 2.0 - Core Logic Refinement

**New in v2.0:**
- ✅ **Debouncing System**: Prevents key-repeat spam (100ms threshold)
- ✅ **Enhanced Note System**: Support for note types (tip, warning, info, success) and custom positions
- ✅ **Better Error Handling**: Robust config validation and WebSocket resilience
- ✅ **Backward Compatible**: Existing configs work without changes
- ✅ **Figma-Ready**: Infrastructure for pixel-perfect design implementation

[See CHANGELOG.md for detailed changes](./CHANGELOG.md)

## Features

- Real-time keyboard capture with smart filtering
- **NEW**: Debouncing prevents held-key spam
- Customizable teaching notes triggered by hotkey combinations
- **NEW**: Note types and positions (ready for Figma implementation)
- Combo-only display mode (CTRL+X, SHIFT+R) with whitelist exceptions
- Multi-language keyboard support with English-only display
- Animated overlay with brand-consistent design system
- WebSocket-based architecture with automatic reconnection
- **NEW**: Enhanced error logging and connection tracking
- Font integration with Suisse Intl typography
- System tray integration with pause/resume controls
- Auto-start with Windows via Task Scheduler

## Requirements

- Windows 10/11
- Python 3.8+
- OBS Studio 27.0+
- Administrator privileges (for global keyboard hooks)

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or manually:
```bash
pip install websockets keyboard pyyaml pystray pillow
```

### 2. Configure Lessons

Edit `lessons.yml` to define your hotkeys and teaching notes.

**Simple format (recommended for now):**
```yaml
notes:
  "ctrl+1": "Open timeline and check markers"
  "ctrl+2": "Duplicate layer and adjust position"
  "shift+r": "Render preview at half resolution"
  "alt+n": "Create null object and parent selection"

display:
  combo_only: true
  show_modifiers_alone: false
  whitelist_keys:
    - "["
    - "-"
    - "="
  exclude_combos:
    - "ctrl+c"
    - "ctrl+v"

theme:
  accent: "#ee2600"
  text: "#000000"

ui:
  keystroke_duration_ms: 1200
  note_duration_ms: 4000
```

**Advanced format (for Figma integration):**
```yaml
notes:
  - trigger: "ctrl+1"
    type: "tip"              # info, tip, warning, success
    position: "stack"        # Position identifier
    duration_ms: 5000        # Custom duration
    text: "Open timeline and check markers"

  - trigger: "ctrl+2"
    type: "warning"
    position: "center"
    duration_ms: 6000
    text: "Check layer settings before duplicating"
```

See `lessons.yml` for detailed examples of both formats.

### 3. Start the Daemon

**Important:** Must run as Administrator for keyboard hooks to function.

#### Manual Start (Testing)

```bash
# Right-click run_daemon.bat and select "Run as administrator"
# OR
python hotkey_daemon.py
```

Expected output:
```
🎬 OBS Hotkey Daemon v2.0 Starting...

📋 Loaded 4 hotkey notes from lessons.yml
⚙️  Debouncing: 100ms (prevents key-repeat spam)
⚙️  Combo only: True
⚙️  Whitelisted keys: 3
⚙️  Excluded combos: 2

⌨️  Monitoring keyboard...
⚠️  Make sure to run as Administrator on Windows!
🔔 System tray icon added - right-click to control

✓ WebSocket server running on 127.0.0.1:8765
```

The daemon will now appear in your system tray with a keyboard icon. Right-click the icon to:
- **Pause/Resume** keyboard capture
- **Quit** the daemon

#### Auto-Start with Windows (Recommended)

To have the daemon start automatically when Windows boots:

1. Right-click `setup_autostart.bat` and select **"Run as administrator"**
2. The script creates a Task Scheduler entry that runs at login with admin privileges
3. The daemon will run silently in the background with only a system tray icon
4. **Test**: Log out and back in - system tray icon should appear automatically

**Troubleshooting auto-start**: Run `diagnose_autostart.bat` as administrator

To remove auto-start:
- Right-click `remove_autostart.bat` and run as administrator
- Or open Task Scheduler and delete "OBS Hotkey Daemon" task

**Detailed guide**: See [AUTO-START-GUIDE.md](./AUTO-START-GUIDE.md) for complete troubleshooting

### 4. Configure OBS Browser Source

1. Add **Browser Source** to your scene
2. Enable **Local file** checkbox
3. Browse to `overlay.html` in project directory
4. Set dimensions: **Width: 1920, Height: 1080** (match canvas resolution)
5. Set **FPS: 30**
6. **Disable** "Shutdown source when not visible"
7. Confirm settings

## Configuration

### Display Filtering

Control keystroke visibility with granular filtering options:

**combo_only**: When enabled, shows only modifier combinations (CTRL+X, ALT+S), hiding single keystrokes unless whitelisted.

**whitelist_keys**: Array of keys that display even without modifiers. Useful for bracket keys, operators, and special characters frequently used in teaching contexts.

**exclude_combos**: Array of hotkey combinations to suppress. Prevents noise from common system shortcuts like copy/paste during recordings.

**show_modifiers_alone**: When disabled, prevents lone CTRL/ALT/SHIFT keystrokes from displaying. Recommended setting: false.

### Theme Customization

Modify theme colors in `lessons.yml`:

```yaml
theme:
  accent: "#ee2600"  # Primary notification background color
  text: "#000000"    # Text color for readability
```

Alternatively, override via URL parameters in OBS Browser Source:
```
file:///path/to/overlay.html?accent=%23ee2600&text=%23000000
```

### Font Configuration

The overlay uses Suisse Intl typeface located in `.claude/fonts/SuisseIntl/`. Font loading occurs automatically via `@font-face` declaration in `overlay.html`.

To modify typography, update the font-family CSS property or replace font files in the designated directory.

## Architecture

### Components

**hotkey_daemon.py**: Python daemon with global keyboard hook integration. Captures keystroke events, applies filtering logic, matches against configured notes, and broadcasts via WebSocket server.

**overlay.html**: Browser-based overlay client. Maintains WebSocket connection to daemon, renders keystroke displays and teaching notes with CSS animations, supports theme customization via URL parameters.

**lessons.yml**: YAML configuration defining hotkey-to-note mappings, display filter rules, theme colors, and UI behavior settings.

### Communication Protocol

WebSocket messages follow JSON structure:

**Keystroke message (v2.0):**
```json
{
  "type": "keystroke",
  "text": "CTRL + R",
  "duration_ms": 1200,
  "ts": 1698234567.89
}
```

**Note message (v2.0 - enhanced):**
```json
{
  "type": "note",
  "text": "Render preview at half resolution",
  "note_type": "tip",
  "position": "stack",
  "duration_ms": 4000,
  "ts": 1698234567.89
}
```

**Connection logging:**
```
✓ Overlay connected (1 total)
⚠️  Overlay disconnected (0 remaining)
```

### Multi-Language Keyboard Support

The daemon implements scan code to English key mapping, ensuring consistent English-only display regardless of system keyboard layout (Hebrew, Arabic, Cyrillic, etc.). Hardware scan codes map directly to QWERTY positions for reliable cross-language operation.

## Development

### File Structure

```
obs-ys-notifications/
├── .claude/
│   └── fonts/
│       └── SuisseIntl/         # Typography assets
├── hotkey_daemon.py            # Keyboard capture daemon
├── overlay.html                # OBS browser overlay
├── lessons.yml                 # Configuration file
├── run_daemon.bat              # Admin launcher script (console mode)
├── run_daemon_silent.vbs       # Silent launcher (background mode)
├── setup_autostart.bat         # Configure auto-start with Windows
├── remove_autostart.bat        # Remove auto-start configuration
├── requirements.txt            # Python dependencies
├── test_config.py              # Configuration validator
└── README.md                   # Documentation
```

### Testing Configuration

Validate `lessons.yml` syntax before deployment:

```bash
python test_config.py
```

### Code Quality

Syntax validation:
```bash
python -m py_compile hotkey_daemon.py
```

## Troubleshooting

**Keystrokes not displaying:**
- Verify daemon running with Administrator privileges (check system tray icon)
- Right-click system tray icon and ensure daemon is not paused
- Confirm OBS Browser Source is active and visible
- Check WebSocket connection status in daemon console
- Ensure firewall not blocking localhost:8765

**Teaching notes not triggering:**
- Validate hotkey syntax in `lessons.yml` matches exact combination
- Monitor daemon console for "Note triggered" confirmation messages
- Check combo normalization (spaces removed, lowercase comparison)

**Overlay not visible in OBS:**
- Verify Browser Source local file path is absolute and correct
- Confirm "Shutdown when not visible" option is disabled
- Refresh Browser Source (right-click context menu)
- Check browser console for JavaScript errors

**Hebrew/RTL text appearing:**
- Restart daemon to load scan code mapping
- Verify `overlay.html` contains `lang="en" dir="ltr"` attributes
- Clear OBS browser cache and refresh source

**Performance issues:**
- Reduce FPS in Browser Source settings (30 recommended)
- Check CPU usage of `hotkey_daemon.py` process
- Verify no memory leaks in long-running sessions

## License

MIT License - See repository for full license text.

## Contributing

Contributions welcome. Please open issues for bugs or feature requests. Submit pull requests for code improvements.

## Repository

https://github.com/yamb0x/obs-custom-notifications
