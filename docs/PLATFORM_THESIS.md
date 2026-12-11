# VortexA Platform Thesis

**Status:** Foundational — governs product and engineering decisions  
**Version:** 1.0 · 2026-12-01

## One sentence

VortexA is the **release authority for robot descriptions**: a canonical model, provenance, multi-format emit, and **evidence** that what you ship is structurally sound, physically plausible within declared limits, and consistent across targets.

## What we are not

- Not a full CAD system  
- Not a replacement for MuJoCo, Isaac, or Gazebo  
- Not a safety-certification body  
- Not defined by Termux — Termux/Android is a **first-class field client**, not the architecture ceiling  

## Why this exists

Teams lose weeks when URDF/MJCF/USD copies drift: syntax passes, simulation fails, inertia was guessed, hierarchy was simplified in silence. CAD and simulators are strong; the **integrity layer between them** is weak.

## Core jobs (platform)

1. **Author / import** a robot description into a **canonical model**  
2. **Validate** structure and semantics; label estimates  
3. **Emit** URDF / MJCF / (subset) USD / ROS 2 description with an **export report**  
4. **Equivalence checks** — invariants across emits (mass, limits, sample FK poses)  
5. **Release record** — versioned evidence pack for humans and CI  

## Deployment posture

| Horizon | Priority |
|---------|----------|
| **On the go** | Offline-first Studio + bridge on phone/laptop; no cloud required |
| **Africa-wide** | Low-bandwidth install, offline demos, desktop + Android paths, docs that work without always-on CDN |
| **Global** | Same core; add CI oracles, desktop installers, optional team features |

Architecture is **local-first, evidence-centric**. Cloud is optional later, never the source of truth for the model.

## Non-negotiables

- Provenance visible (estimated ≠ measured)  
- Structural completeness ≠ simulator verification  
- No silent topology invention  
- Support matrix is law; claims outside it are bugs in marketing  

## Access doctrine (Global South & under-resourced labs)

- **Price:** core forever free; no paywall on design, validate, export  
- **Bandwidth:** vendor assets in-tree; works after one offline install  
- **Hardware:** phone-class and laptop-class are first-class  
- **Quality bar:** a feature is shipped only when its workflow works, fails visibly, and is documented in SUPPORT_MATRIX  
- **Sovereignty:** models and exports stay on the user’s machine by default  

Western commercial stacks (CAD seats, cloud sim) are excellent and expensive. VortexA exists so capable engineers are not blocked by price or connectivity.

## Success metric

A lab in Nairobi or Berlin can install VortexA offline, build or import a robot, validate, export, and hold a **report** that states exactly what was preserved, approximated, and not tested — then load artifacts in their toolchain with fewer surprises.
