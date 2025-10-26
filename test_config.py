import yaml
try:
    with open('lessons.yml', 'r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)
    if 'theme' in cfg:
        print('Theme configuration: OK')
    if 'notes' in cfg:
        print(f'Hotkey notes: {len(cfg["notes"])} configured')
    if 'ui' in cfg:
        print('UI configuration: OK')
    if 'display' in cfg:
        print('Display rules: OK')
        print(f'  Combo only: {cfg["display"].get("combo_only")}')
        print(f'  Whitelisted keys: {len(cfg["display"].get("whitelist_keys", []))}')
        print(f'  Excluded combos: {len(cfg["display"].get("exclude_combos", []))}')
    print('Configuration is valid!')
except Exception as e:
    print(f'ERROR: {e}')
    import sys
    sys.exit(1)
