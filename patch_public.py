from pathlib import Path

p = Path("server.py")
s = p.read_text(encoding="utf-8")
assert "PUBLIC_MODE" not in s, "already patched"

HELPERS = '''
import time as _time
import weakref as _weakref

PUBLIC_MODE = os.environ.get("VORTEXA_PUBLIC", "").strip().lower() in ("1", "true", "yes")
PUBLIC_BLOCKED = {
    "save_project", "load_project", "list_projects",
    "motion_save", "motion_list", "import_urdf",
}
RATE_PER_SEC = float(os.environ.get("VORTEXA_RATE_PER_SEC", "5"))
RATE_BURST = float(os.environ.get("VORTEXA_RATE_BURST", "10"))
_BUCKETS = _weakref.WeakKeyDictionary()

def _rate_ok(ws) -> bool:
    now = _time.monotonic()
    try:
        tokens, last = _BUCKETS.get(ws, (RATE_BURST, now))
        tokens = min(RATE_BURST, tokens + (now - last) * RATE_PER_SEC)
        ok = tokens >= 1
        _BUCKETS[ws] = (tokens - 1 if ok else tokens, now)
        return ok
    except TypeError:
        return True
'''

ORIGIN = '''
if PUBLIC_MODE:
    _allowed = {o.rstrip("/") for o in ALLOWED_ORIGINS}
    if not origin or origin.rstrip("/") not in _allowed:
        logger.warning("Public mode rejected origin %s from %s", origin, client)
        await websocket.close(code=1008, reason="origin not allowed")
        return
'''

GATE = '''
if PUBLIC_MODE:
    if action in PUBLIC_BLOCKED:
        await websocket.send(json.dumps({"status": "error", "action": action,
            "message": "Not available in the public demo. Run Vortexa locally for file and project features."}))
        continue
    if not _rate_ok(websocket):
        await websocket.send(json.dumps({"status": "error", "action": action,
            "message": "Rate limit exceeded. Please slow down."}))
        continue
'''

def line_start(s, needle):
    i = s.find(needle)
    assert i != -1, "anchor not found: " + needle
    return s.rfind(chr(10), 0, i) + 1

def indent_of(s, i):
    j = i
    while s[j] == " ":
        j += 1
    return s[i:j]

def indent_block(block, ind):
    return chr(10).join((ind + l) if l.strip() else l
                        for l in block.strip(chr(10)).split(chr(10)))

# 1. helpers at module level, before TEMPLATES_DIR
i = line_start(s, 'TEMPLATES_DIR = ROOT / "assets" / "templates"')
s = s[:i] + HELPERS.lstrip(chr(10)) + chr(10) + chr(10) + s[i:]

# 2. origin check, matching the logger line's indent
i = line_start(s, 'logger.info("Client connected')
ind = indent_of(s, i)
s = s[:i] + indent_block(ORIGIN, ind) + chr(10) + s[i:]

# 3. public gate after action = data.get, same indent
i = line_start(s, 'action = data.get("action")')
ind = indent_of(s, i)
j = s.find(chr(10), i) + 1
s = s[:j] + indent_block(GATE, ind) + chr(10) + s[j:]

# 4. skip token gate in public mode
old = 'if action in protected and auth_required:'
assert s.count(old) == 1, "token gate anchor"
s = s.replace(old, 'if action in protected and auth_required and not PUBLIC_MODE:')

# 5. hide error details in public mode
old = '"message": str(e),'
assert s.count(old) >= 1, "error anchor"
s = s.replace(old, '"message": ("Internal error" if PUBLIC_MODE else str(e)),')

p.write_text(s, encoding="utf-8")
print("patched OK")
