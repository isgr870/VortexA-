# VortexA milestones scorecard

**Vision:** Local-first robot **description release authority** — creative design control, honest exports, evidence before sim or metal.

**Product stage:** Early design studio (not safety certification, not full CAD/sim).

## Milestone map (as of v3.9.1)

| ID | Milestone | Status |
|----|-----------|--------|
| M1 | Local offline Studio + bridge (phone & desktop path) | **Done** |
| M2 | Canonical structural validation + provenance language | **Done** |
| M3 | URDF export with evidence report | **Done** |
| M4 | MJCF parent hierarchy + evidence report | **Done** |
| M5 | USD structural export (honest limits) + report | **Done** |
| M6 | Equivalence invariants (mass, limits, FK; MJCF mass) | **Done** |
| M7 | CI gate on equivalence | **Done** |
| M8 | ROS 2 *description* package + evidence | **Done** |
| M9 | Physical materials catalog + BOM / fab brief | **Done** |
| M10 | Single **release pack** (exports + BOM + equivalence) | **Done** (v3.9.1) |
| M11 | Desktop installers attached to GitHub Releases | Partial (workflows exist) |
| M12 | Pose-aware collision / full 6D IK | Partial / experimental |
| M13 | Branched topology first-class in all exporters | Partial |
| M14 | External sim load oracles (MuJoCo/Gazebo in CI) | Planned |
| M15 | Capacitor APK / signed stores | Planned |
| M16 | Optional team cloud sync | Non-goal for core |

## Goals alignment

| Goal | How VortexA serves it |
|------|------------------------|
| Creative control | Blueprints, TexaKit, from-scratch, multi-template |
| Know before physical build | Materials catalog, BOM, fabrication brief |
| Industry-credible descriptions | Evidence reports, equivalence, release pack |
| Africa-wide / on the go | Offline local-first, Termux path, no cloud required |
| Not mediocre claims | Support matrix; `not_tested` until oracles exist |

## Explicit non-goals (still)

- Replacing SolidWorks / Onshape / Isaac
- Safety-rated control or motor drivers
- Guaranteeing Gazebo/Isaac acceptance without external validation
