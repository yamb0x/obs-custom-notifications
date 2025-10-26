# OBS Keystroke Overlay

Simple browser-based overlay for OBS that shows keyboard shortcuts and notes.

## What It Does

- Captures keyboard input (combos like CTRL+L, SHIFT+R)
- Shows them in OBS as animated overlays
- Can display custom notes for teaching
- Filters out noise (single keys, frequent combos)

## What We Built

**Core System:**
- Python daemon captures keyboard → sends via WebSocket → HTML overlay in OBS
- Smart filtering: only shows combos, whitelisted keys, excludes noisy stuff
- Note priority: when you trigger a note, it shows ONLY the note (not the keystroke)

**Fixed Issues:**
1. SHIFT+SHIFT bug (modifiers alone showing up)
2. Single key spam (A, B, C showing constantly)
3. Note + keystroke overlap (now notes suppress keystrokes)

**Config (lessons.yml):**
```yaml
theme:
  accent: "#ff3b00"

display:
  combo_only: true
  whitelist_keys: ["[", "]", "-", "="]
  exclude_combos: ["ctrl+c", "alt+tab"]

notes:
  "ctrl+1": "Your teaching note here"
```

## Next Steps

**Design improvements:**
- Font integration (Google Fonts)
- Theme presets (neon, minimal, bold)
- Better animations

## Quick Start

```bash
# Install
py -m pip install -r requirements.txt

# Run (as admin)
.\run_daemon.bat

# OBS: Add Browser Source → overlay.html (1920x1080, uncheck "shutdown when not visible")
```

That's it!
