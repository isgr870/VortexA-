# Deployment — on the go, Africa-wide, then global

## Principles

1. **Local-first** — full Studio without cloud  
2. **Low bandwidth** — zip / git install; vendor assets in-tree  
3. **Field capable** — phone or laptop in the lab or workshop  
4. **Same core everywhere** — one bridge protocol, one canonical model  

## Path A — Android on the go (Termux)

```bash
pkg install python git
cd ~
git clone https://github.com/isgr870/VortexA-.git VortexA
cd VortexA
pip install -r requirements.txt
chmod +x texup texoff
./texup
```

Open `http://127.0.0.1:8080` in the device browser.  
Stop with `./texoff`.

Works offline after install. Suitable for demos, teaching, field sketching of robots.

## Path B — Linux workstation

```bash
git clone https://github.com/isgr870/VortexA-.git && cd VortexA-
pip install -r requirements-dev.txt
pytest -q
python packaging/desktop_entry.py
# or: python server.py & python -m http.server 8080 --bind 127.0.0.1
```

## Path C — Windows / macOS

Use release desktop zips when CI smoke is green for that tag.  
Extract → run app. Prefer source path if package unverified.

## Africa-wide rollout (practical)

| Step | Action |
|------|--------|
| 1 | Distribute offline zip + checksum on USB / local mirror |
| 2 | Train on 6-DoF template → validate → export URDF |
| 3 | Universities / hubs: Linux lab image with preinstalled VortexA |
| 4 | WhatsApp/Telegram share of DEMO.md + SUPPORT_MATRIX (no CDN dependency for core app) |
| 5 | Collect export reports from real robots — feed golden tests |

Do **not** require foreign cloud accounts for core value.

## Global later

- CI equivalence oracles (MuJoCo/URDF consumers) on GitHub runners  
- Signed desktop installers  
- Optional team project sync — never mandatory for single-user integrity  

## Security default

Bind `127.0.0.1` only. Set `VORTEXA_ALLOW_LAN=1` only on trusted networks.
