# Deployment — any machine, then field, then scale

## Principles

1. **Local-first** — full Studio without cloud  
2. **Low bandwidth** — zip / git; vendor assets in-tree  
3. **Field capable** — phone or laptop  
4. **Same core everywhere** — one bridge, one UI, one canonical model  
5. **Not Termux-limited** — Termux is one client among many  

## Universal path (recommended)

```bash
git clone https://github.com/isgr870/VortexA-.git
cd VortexA-
pip install -r requirements.txt   # minimal; works offline after download
python launch_vortexa.py          # UI + bridge; opens browser
```

Stop with Ctrl+C.  
Env: `VORTEXA_HOST`, `VORTEXA_PORT`, `HTTP_PORT`, `VORTEXA_NO_BROWSER=1`.

## Path A — Android (Termux field client)

```bash
pkg install python git
cd ~
git clone https://github.com/isgr870/VortexA-.git VortexA
cd VortexA
pip install -r requirements.txt
./texup    # or: python launch_vortexa.py
```

## Path B — Linux / macOS workstation

```bash
python launch_vortexa.py
# or: python packaging/desktop_entry.py
pytest -q   # optional quality gate
```

## Path C — Windows

- Release desktop zip when available, **or**
- Python 3 from python.org → same `launch_vortexa.py`

## Offline / low-connectivity distribution

| Step | Action |
|------|--------|
| 1 | Ship `VortexA-vX.Y.Z.zip` + SHA256 on USB or local mirror |
| 2 | `pip install -r requirements.txt` once (or vendor wheels on USB) |
| 3 | `python launch_vortexa.py` |
| 4 | Curriculum: template → validate → export URDF → BOM |

No foreign cloud account required for core value.

## Security default

Bind `127.0.0.1` only. `VORTEXA_ALLOW_LAN=1` only on trusted networks.
