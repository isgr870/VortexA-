# Access — Global South first, quality non-negotiable

## Promise

VortexA’s **core** is free, offline-capable, and MIT-licensed.  
Labs in Nairobi, Lagos, Dhaka, São Paulo, or rural campuses should not need:

- Cloud subscriptions to design a robot  
- High-end GPU workstations to export URDF / ROS 2 / MJCF  
- Expensive CAD seats for structural robot description work  

**Inexpensive ≠ low quality.** Features ship when they work end-to-end, not as placeholders.

## Who it is for

| User | What VortexA gives |
|------|---------------------|
| University lab (limited budget) | Templates, validate, export, BOM, release pack |
| Hardware startup (pre-seed) | Description integrity before sim/CAD spend |
| Educator / makerspace | Phone or laptop field client, offline demos |
| Engineer on a bus or generator power | Local-only Studio; no always-on internet |

## What “top tier” means here

1. **Honest claims** — structural validation ≠ physics certification  
2. **Working exports** — URDF / ROS 2 / MJCF / USD with reports  
3. **Provenance** — estimated mass/inertia labeled  
4. **Same core everywhere** — Android, Linux, Windows, macOS, browser UI  
5. **No artificial feature locks** on core design/export  

## Not limited to Termux

| Platform | How |
|----------|-----|
| **Any Python 3.10+** | `python launch_vortexa.py` |
| **Linux / macOS / Windows** | Source or desktop release zip |
| **Android** | Termux is a *client*, not the product ceiling |
| **Web UI** | Local HTTP + bridge (data stays on device) |

Architecture: local bridge + static UI + canonical model. Termux is one install path.

## Cost posture

| Layer | Cost |
|-------|------|
| Core Studio (this repo) | **Free** (MIT) |
| Self-host / air-gap | **Free** |
| Optional future team/cloud | Never required for single-user integrity |

Compare to commercial robot CAD/sim seats (often thousands USD/year). VortexA competes on **access + evidence**, not on replacing SolidWorks or Isaac.

## Rollout (practical)

1. Offline zip + checksum on USB / university mirror  
2. One command: `python launch_vortexa.py`  
3. Teach: template → joints → validate → export URDF → open in ROS/Gazebo when available  
4. Collect real export reports → golden tests  

See [DEPLOYMENT.md](DEPLOYMENT.md) and [PLATFORM_THESIS.md](PLATFORM_THESIS.md).
