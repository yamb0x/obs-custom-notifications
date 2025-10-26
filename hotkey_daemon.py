# hotkey_daemon.py
import asyncio, json, yaml, time
import websockets, keyboard

CFG = yaml.safe_load(open("lessons.yml", "r", encoding="utf-8"))

HOST, PORT = "127.0.0.1", 8765
CLIENTS = set()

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

def normalize(combo: str):
    """Normalize hotkey combo for matching"""
    return combo.lower().replace(" ", "")

def is_whitelisted(key_name: str) -> bool:
    """Check if a key is in the whitelist"""
    whitelist = CFG.get("display", {}).get("whitelist_keys", [])
    return key_name.lower() in [k.lower() for k in whitelist]

def is_excluded(combo_normalized: str) -> bool:
    """Check if a combo is in the exclusion list"""
    exclude_list = CFG.get("display", {}).get("exclude_combos", [])
    return combo_normalized in [normalize(e) for e in exclude_list]

async def ws_server():
    """WebSocket server to communicate with overlay"""
    async def handler(ws):
        CLIENTS.add(ws)
        try:
            await ws.wait_closed()
        finally:
            CLIENTS.remove(ws)

    async with websockets.serve(handler, HOST, PORT):
        print(f"✓ WebSocket server running on {HOST}:{PORT}")
        await asyncio.Future()

def send_all(msg):
    """Send message to all connected overlay clients"""
    dead = []
    for ws in list(CLIENTS):
        try:
            asyncio.run_coroutine_threadsafe(ws.send(json.dumps(msg)), loop)
        except Exception:
            dead.append(ws)
    for ws in dead:
        CLIENTS.discard(ws)

def on_any_key(e):
    """Handle any keyboard event"""
    # Get config options
    combo_only = CFG.get("display", {}).get("combo_only", True)
    show_modifiers_alone = CFG.get("display", {}).get("show_modifiers_alone", False)

    # Force English key name by using scan code mapping
    # This prevents Hebrew/RTL keyboard layout interference
    if hasattr(e, 'scan_code') and e.scan_code in SCAN_CODE_MAP:
        key_name = SCAN_CODE_MAP[e.scan_code]
    else:
        key_name = e.name.lower() if e.name else ""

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

    # Check if this triggers a note FIRST
    note_triggered = False
    for hk, note in CFG.get("notes", {}).items():
        if normalize(hk) == combo_normalized:
            # Send ONLY the note, not the keystroke
            send_all({
                "type": "note",
                "text": note,
                "ts": time.time()
            })
            print(f"📝 Note triggered: {note}")
            note_triggered = True
            break

    # Only send keystroke display if no note was triggered
    if not note_triggered:
        send_all({
            "type": "keystroke",
            "text": keystroke_text,
            "ts": time.time()
        })

if __name__ == "__main__":
    print("🎬 OBS Hotkey Daemon Starting...")
    print(f"📋 Loaded {len(CFG.get('notes', {}))} hotkey notes from lessons.yml")

    # Display config info
    display_cfg = CFG.get("display", {})
    print(f"⚙️  Combo only: {display_cfg.get('combo_only', True)}")
    print(f"⚙️  Whitelisted keys: {len(display_cfg.get('whitelist_keys', []))}")
    print(f"⚙️  Excluded combos: {len(display_cfg.get('exclude_combos', []))}")

    print("⌨️  Press key combinations to test...")
    print("⚠️  Make sure to run as Administrator on Windows!")
    print()

    # Hook keyboard globally
    keyboard.on_press(on_any_key, suppress=False)

    # Start WebSocket server
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(ws_server())
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
