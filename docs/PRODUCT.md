# Vortexa Studio — Product brief

## One line (v3.9.x)
Offline robot **design, integrity, and release** studio: sketch kinematics, validate structure, export with evidence, BOM/fabrication brief, release pack.

## Who it is for
- Students and labs teaching robot modeling without heavy installs
- Engineers prototyping arm / mobile topologies on phone or laptop
- Teams that need a clean authoring step **before** full simulators

## What works today
| Capability | Status |
|------------|--------|
| Blueprint library (arms, humanoid, hexapod, rover, quadrotor) | Yes |
| Canonical validate + export evidence reports | Yes |
| Equivalence (mass / limits / FK samples) | Yes (bounded invariants) |
| Materials + BOM + fabrication brief | Yes (estimates) |
| Release pack (manifest + artifacts) | Yes |
| 3D view + joint control + position IK | Yes |
| Structural health scoring | Heuristic — **not** simulator import verification |
| Export target “readiness” labels | Structural completeness only (`compatibility_verification: not_tested`) |
| URDF / ROS 2 package skeleton / MJCF / USD export | Yes |
| Local offline operation (Termux + desktop) | Yes |
| Physical robot control | No |
| Certified collision safety | No |

## Differentiation
- **Offline-first** and phone-capable (Termux), not cloud-locked
- End-to-end path: template → pose → validate → export
- Honest labeling of experimental vs production-grade features

## Business readiness
- MIT licensed public core
- CI, security policy, branch protection on `main`
- Installer workflows for Windows / Linux / macOS

## Ask for partners / investors
Funding or collaboration should target: deeper kinematics, exporter certification pipelines, and mobile packaging — not a rewrite of the existing design loop.


## Quality rule (non-negotiable)

A UI control is **not a feature** until:

1. The end-to-end workflow works on a clean install  
2. Failure modes are visible (not silent no-ops)  
3. SUPPORT_MATRIX lists it under implemented or partial with limits  
4. At least one automated or documented manual check exists  

Placeholder buttons are bugs. Global South users cannot waste time on demos that do not export.

## Affordability

Core Studio: **free (MIT)**. Cost to a student lab ≈ electricity + optional hardware for physical robots. Software seat cost target: **$0** for design/validate/export.
