# hotkey_daemon.py
import asyncio, json, yaml, time, threading, sys
import websockets, keyboard
from pystray import Icon, Menu, MenuItem
from PIL import Image, ImageDraw
from typing import Dict, Any, Optional

# Load and validate config
try:
    with open("lessons.yml", "r", encoding="utf-8") as f:
        CFG = yaml.safe_load(f)
    if not isinstance(CFG, dict):
        raise ValueError("Config must be a dictionary")
except FileNotFoundError:
    print("❌ Error: lessons.yml not found!")
    sys.exit(1)
except yaml.YAMLError as e:
    print(f"❌ Error parsing lessons.yml: {e}")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error loading config: {e}")
    sys.exit(1)

HOST, PORT = "127.0.0.1", 8765
CLIENTS = set()

# Global state
daemon_running = False
icon_instance = None
loop = None

# Debouncing system - prevents key-repeat spam
last_events: Dict[str, float] = {}  # {key_name: timestamp}
DEBOUNCE_MS = 100  # Ignore repeated key events within 100ms

# Modifier keys that shouldn't be shown alone
MODIFIERS = {'ctrl', 'alt', 'shift', 'left ctrl', 'right ctrl', 'left alt', 'right alt', 'left shift', 'right shift'}

# Scan code to English key mapping (for Hebrew/non-Latin keyboards)
SCAN_CODE_MAP = {
    # Letters
    30: 'a', 48: 'b', 46: 'c', 32: 'd', 18: 'e', 33: 'f', 34: 'g', 35: 'h',
    23: 'i', 36: 'j', 37: 'k', 38: 'l', 50: 'm', 49: 'n', 24: 'o', 25: 'p',
    16: 'q', 19: 'r', 31: 's', 20: 't', 22: 'u', 47: 'v', 17: 'w', 45: 'x',
    21: 'y', 44: 'z',
    # Numbers
    2: '1', 3: '2', 4: '3', 5: '4', 6: '5', 7: '6', 8: '7', 9: '8', 10: '9', 11: '0',
    # Special keys
    12: '-', 13: '=', 26: '[', 27: ']', 39: ';', 40: "'", 41: '`', 43: '\\',
    51: ',', 52: '.', 53: '/',
}

def normalize(combo: str) -> str:
    """Normalize hotkey combo for matching"""
    return combo.lower().replace(" ", "")

def should_process_key(key_name: str, current_time: float) -> bool:
    """Check if key event should be processed (debouncing)"""
    last_time = last_events.get(key_name, 0)
    if current_time - last_time < DEBOUNCE_MS / 1000:
        return False
    last_events[key_name] = current_time
    return True

def get_config_value(path: str, default: Any = None) -> Any:
    """Safely get nested config value with dot notation (e.g., 'display.combo_only')"""
    keys = path.split('.')
    value = CFG
    for key in keys:
        if isinstance(value, dict):
            value = value.get(key)
        else:
            return default
    return value if value is not None else default

def is_whitelisted(key_name: str) -> bool:
    """Check if a key is in the whitelist"""
    whitelist = get_config_value("display.whitelist_keys", [])
    if not isinstance(whitelist, list):
        return False
    return key_name.lower() in [k.lower() for k in whitelist]

def is_excluded(combo_normalized: str) -> bool:
    """Check if a combo is in the exclusion list"""
    exclude_list = get_config_value("display.exclude_combos", [])
    if not isinstance(exclude_list, list):
        return False
    return combo_normalized in [normalize(e) for e in exclude_list]

def parse_note_config(note_data: Any) -> Optional[Dict[str, Any]]:
    """Parse note configuration (supports both old dict and new list format)"""
    # Old format: {"ctrl+1": "text"}
    if isinstance(note_data, dict) and not any(k in note_data for k in ['trigger', 'type', 'position']):
        # This is the old format, convert it
        old_notes = {}
        for trigger, text in note_data.items():
            if isinstance(text, str):
                old_notes[normalize(trigger)] = {
                    "trigger": trigger,
                    "type": "info",
                    "position": "stack",
                    "duration_ms": get_config_value("ui.note_duration_ms", 4000),
                    "text": text
                }
        return old_notes

    # New format: [{"trigger": "ctrl+1", "type": "tip", ...}]
    if isinstance(note_data, list):
        new_notes = {}
        for note in note_data:
            if isinstance(note, dict) and "trigger" in note and "text" in note:
                trigger_normalized = normalize(note["trigger"])
                new_notes[trigger_normalized] = {
                    "trigger": note["trigger"],
                    "type": note.get("type", "info"),
                    "position": note.get("position", "stack"),
                    "duration_ms": note.get("duration_ms", get_config_value("ui.note_duration_ms", 4000)),
                    "text": note["text"]
                }
        return new_notes

    return {}

async def ws_server():
    """WebSocket server to communicate with overlay"""
    async def handler(ws):
        CLIENTS.add(ws)
        print(f"✓ Overlay connected ({len(CLIENTS)} total)")
        try:
            await ws.wait_closed()
        finally:
            CLIENTS.remove(ws)
            print(f"⚠️  Overlay disconnected ({len(CLIENTS)} remaining)")

    try:
        async with websockets.serve(handler, HOST, PORT):
            print(f"✓ WebSocket server running on {HOST}:{PORT}")
            await asyncio.Future()
    except OSError as e:
        print(f"❌ Error starting WebSocket server: {e}")
        print(f"⚠️  Port {PORT} may already be in use")
        raise
    except Exception as e:
        print(f"❌ WebSocket server error: {e}")
        raise

def send_all(msg: Dict[str, Any]) -> None:
    """Send message to all connected overlay clients"""
    if not CLIENTS:
        return  # No clients connected, skip

    dead = []
    for ws in list(CLIENTS):
        try:
            asyncio.run_coroutine_threadsafe(ws.send(json.dumps(msg)), loop)
        except Exception as e:
            print(f"⚠️  Error sending to client: {e}")
            dead.append(ws)
    for ws in dead:
        CLIENTS.discard(ws)

def create_tray_icon():
    """Create a simple icon for the system tray"""
    # Create a simple 64x64 icon with a keyboard symbol
    img = Image.new('RGB', (64, 64), color='#1a1a1a')
    draw = ImageDraw.Draw(img)

    # Draw a simple keyboard representation
    draw.rectangle([8, 24, 56, 48], fill='#4CAF50', outline='#2E7D32', width=2)
    draw.rectangle([12, 28, 20, 36], fill='#FFFFFF')
    draw.rectangle([24, 28, 32, 36], fill='#FFFFFF')
    draw.rectangle([36, 28, 44, 36], fill='#FFFFFF')
    draw.rectangle([48, 28, 52, 36], fill='#FFFFFF')

    return img

def on_tray_quit(icon, item):
    """Handle quit from system tray"""
    global daemon_running, loop
    print("\n👋 Shutting down from system tray...")
    daemon_running = False

    if loop:
        loop.call_soon_threadsafe(loop.stop)

    icon.stop()

def on_tray_toggle(icon, item):
    """Toggle daemon on/off"""
    global daemon_running
    daemon_running = not daemon_running

    if daemon_running:
        print("▶️  Daemon resumed")
    else:
        print("⏸️  Daemon paused")

    # Update menu state
    icon.update_menu()

def get_toggle_text():
    """Get text for toggle menu item based on current state"""
    return "⏸️  Pause" if daemon_running else "▶️  Resume"

def on_any_key(e):
    """Handle any keyboard event"""
    global daemon_running

    # Skip if daemon is paused
    if not daemon_running:
        return

    current_time = time.time()

    # Force English key name by using scan code mapping
    # This prevents Hebrew/RTL keyboard layout interference
    if hasattr(e, 'scan_code') and e.scan_code in SCAN_CODE_MAP:
        key_name = SCAN_CODE_MAP[e.scan_code]
    else:
        key_name = e.name.lower() if e.name else ""

    if not key_name:
        return

    # Check debouncing - prevent key-repeat spam
    if not should_process_key(key_name, current_time):
        return

    # Get config options
    combo_only = get_config_value("display.combo_only", True)
    show_modifiers_alone = get_config_value("display.show_modifiers_alone", False)

    # Check if this key is a modifier itself
    is_modifier_key = key_name in MODIFIERS

    # Don't show modifier keys being pressed alone
    if is_modifier_key and not show_modifiers_alone:
        return

    # Build keystroke parts
    parts = []

    # Add modifiers ONLY if they're currently held down AND this isn't the modifier key itself
    if keyboard.is_pressed('ctrl') and key_name not in ['ctrl', 'left ctrl', 'right ctrl']:
        parts.append("CTRL")
    if keyboard.is_pressed('alt') and key_name not in ['alt', 'left alt', 'right alt']:
        parts.append("ALT")
    if keyboard.is_pressed('shift') and key_name not in ['shift', 'left shift', 'right shift']:
        parts.append("SHIFT")

    # Add the actual key (if it's not a modifier)
    if not is_modifier_key:
        name = key_name.upper()

        # Handle special key names
        aliases = {
            "space": "SPACE",
            "enter": "ENTER",
            "tab": "TAB",
            "esc": "ESC",
            "backspace": "BACKSPACE",
            "delete": "DELETE",
            "up": "↑",
            "down": "↓",
            "left": "←",
            "right": "→"
        }

        display_name = aliases.get(key_name, name)
        parts.append(display_name)

    # If no parts, nothing to show
    if not parts:
        return

    # Check if this is a combo (has modifiers)
    has_modifiers = len(parts) > 1

    # Check if key is whitelisted (use normalized key_name)
    is_special = is_whitelisted(key_name)

    # Apply combo_only filter
    if combo_only and not has_modifiers and not is_special:
        # Skip single keys that aren't whitelisted
        return

    # Build the display text
    keystroke_text = " + ".join(parts)

    # Check exclusion list
    combo_normalized = normalize("+".join(p.lower() for p in parts))
    if is_excluded(combo_normalized):
        return

    # Parse notes configuration (supports both old and new format)
    notes_config = parse_note_config(CFG.get("notes", {}))

    # Check if this triggers a note FIRST
    note_triggered = False
    if combo_normalized in notes_config:
        note_data = notes_config[combo_normalized]

        # Send note with full metadata
        send_all({
            "type": "note",
            "text": note_data["text"],
            "note_type": note_data.get("type", "info"),
            "position": note_data.get("position", "stack"),
            "duration_ms": note_data.get("duration_ms", 4000),
            "ts": current_time
        })
        print(f"📝 {note_data.get('type', 'info').upper()} note triggered: {note_data['text'][:50]}...")
        note_triggered = True

    # Only send keystroke display if no note was triggered
    if not note_triggered:
        send_all({
            "type": "keystroke",
            "text": keystroke_text,
            "duration_ms": get_config_value("ui.keystroke_duration_ms", 1200),
            "ts": current_time
        })

def run_daemon_async():
    """Run the async WebSocket server in a separate thread"""
    global loop, daemon_running

    daemon_running = True
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(ws_server())
    except Exception as e:
        print(f"❌ Error in daemon: {e}")
    finally:
        loop.close()

if __name__ == "__main__":
    print("🎬 OBS Hotkey Daemon v2.0 Starting...")
    print()

    # Parse and display note configuration
    notes_data = CFG.get("notes", {})
    notes_config = parse_note_config(notes_data)
    print(f"📋 Loaded {len(notes_config)} hotkey notes from lessons.yml")

    # Display config info
    combo_only = get_config_value("display.combo_only", True)
    whitelist = get_config_value("display.whitelist_keys", [])
    exclude = get_config_value("display.exclude_combos", [])

    print(f"⚙️  Debouncing: {DEBOUNCE_MS}ms (prevents key-repeat spam)")
    print(f"⚙️  Combo only: {combo_only}")
    print(f"⚙️  Whitelisted keys: {len(whitelist)}")
    print(f"⚙️  Excluded combos: {len(exclude)}")
    print()

    print("⌨️  Monitoring keyboard...")
    print("⚠️  Make sure to run as Administrator on Windows!")
    print("🔔 System tray icon added - right-click to control")
    print()

    # Hook keyboard globally
    keyboard.on_press(on_any_key, suppress=False)

    # Start WebSocket server in background thread
    daemon_thread = threading.Thread(target=run_daemon_async, daemon=True)
    daemon_thread.start()

    # Create and run system tray icon
    icon_image = create_tray_icon()
    menu = Menu(
        MenuItem(
            lambda item: get_toggle_text(),
            on_tray_toggle,
            default=True
        ),
        MenuItem("❌ Quit", on_tray_quit)
    )

    icon_instance = Icon("OBS Hotkey Daemon", icon_image, "OBS Hotkey Daemon", menu)

    try:
        # This blocks until icon.stop() is called
        icon_instance.run()
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
        if loop:
            loop.call_soon_threadsafe(loop.stop)
