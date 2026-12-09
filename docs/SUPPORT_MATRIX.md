# VortexA Support Matrix

**Product version:** 3.11.0  
**Matrix version:** 0.1  
**Rule:** Only rows marked **Supported** may be marketed without qualification.

Legend: **Supported** · **Partial** · **Unsupported** · **Planned**

## Clients & deployment

| Capability | Status | Notes |
|------------|--------|--------|
| Offline Studio (local UI + bridge) | **Supported** | Default; no account required |
| Android / Termux field use | **Supported** | On-the-go path; same bridge protocol |
| Linux desktop (source or package) | **Supported** | Primary engineering workstation |
| Windows / macOS packaged app | **Partial** | Builds exist; verify each release smoke test |
| Cloud multi-tenant SaaS | **Unsupported** | Not required for v3.7 |
| Always-online license server | **Unsupported** | Local-first |

## Model & validation

| Capability | Status | Notes |
|------------|--------|--------|
| Serial chain manipulators | **Supported** | Core path |
| Branching (multi-arm / legs) topology store | **Partial** | Authoring yes; all emitters may not preserve |
| Closed kinematic loops | **Unsupported** | Out of scope v1 canonical |
| Structural validation | **Supported** | Graph, names, finite numbers, mass signs |
| Physics provenance labels | **Supported** | estimated / defaulted / present_in_input |
| Simulator import verification | **Partial** | `compatibility_verification` often `not_tested` until CI oracles land |
| Safety certification | **Unsupported** | Never implied |

## Formats

| Format | Emit | Import | Equivalence test | Notes |
|--------|------|--------|------------------|--------|
| URDF | **Partial** | **Partial** | **Partial** (mass/limits/FK) | Evidence report + equivalence |
| MJCF | **Partial** | Unsupported | **Planned** | Parent hierarchy + evidence report |
| USD / USDA | **Partial** | Unsupported | Unsupported | Structural Z-up; joints as comments only |
| ROS 2 desc. package | **Partial** | — | **Planned** | Skeleton + URDF |
| SDF world | **Unsupported** | — | — | Not v3.7 |

## Computation

| Capability | Status | Notes |
|------------|--------|--------|
| Forward kinematics | **Supported** | Declared joint model |
| Inverse kinematics (position) | **Partial** | Envelope not fully certified |
| Full articulated-body dynamics | **Unsupported** | Design-time approximations only |
| Collision screening | **Partial** | Heuristic; not safety |

## Change control

Bump **Matrix version** when a row moves between Supported / Partial / Unsupported.  
Ship matrix with every release.
