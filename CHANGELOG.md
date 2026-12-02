# Changelog

## 3.8.2 — 2026-12-02
- **UI:** brand version badge synced to 3.8.x (was stuck at v3.5.11)
- Service worker cache name bumped to force refresh on capable browsers

# Changelog

## 3.8.1 — 2026-12-02
- **Equivalence:** MJCF mass-sum check alongside URDF
- **ROS 2 description export:** configurable maintainer; evidence report; no silent `user@vortexa.local` when email provided; documents not-a-control-stack
- Tests: `test_ros2_export.py`; equivalence covers `mjcf_mass_sum`

# Changelog

## 3.8.0 — 2026-12-01
### Three foundation phases
1. **CI equivalence gate** — articulated_arm mass/limits/FK vs URDF on every CI run
2. **USD evidence export** — Z-up structural USDA, no sim-ready claim, joints as comments + report
3. **Import + security** — URDF import preserves mass/inertia/CoM; import_report; fail-closed protected actions

