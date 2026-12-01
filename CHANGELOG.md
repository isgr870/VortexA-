# Changelog

## 3.7.2 — 2026-12-01
- **MJCF evidence export:** parent-field hierarchy (branching supported under worldbody)
- No list-order-only chains; unresolved parents reported
- `export_mjcf` returns `export_report` + writes `.mjcf_export_report.json`
- Tests: `tests/test_mjcf_report.py`

# Changelog

## 3.7.1 — 2026-12-01
- **URDF evidence export:** `generate_urdf_with_report` — preserved / approximated / defaulted / unsupported
- No silent parent fallback (unresolved parent → report error, joint omitted)
- Prefer input mass, inertia tensor, CoM, limits, axis vectors when valid
- Mesh explicitly listed as unsupported in report
- `compile_urdf` writes `.urdf` + `.export_report.json` and returns `export_report`
- Tests: `tests/test_urdf_report.py`

# Changelog

## 3.7.0 — 2026-12-01
- **Platform foundation:** thesis, support matrix, Africa/on-the-go deployment guide
- **Canonical model module** (`scripts/canonical_model.py`) — structural validation + export skeleton
- **Export evidence reports** (`scripts/export_report.py`)
- WebSocket action `canonical_validate`
- Tests: `tests/test_canonical_model.py`
- Direction: robot description **release authority** — not another CAD/sim

## 3.6.6 — 2026-11-26
- Canonical model contract document (ARCH-001)
- Distribution baseline

## 3.6.5 — 2026-11-23
- SEC-001, VXA-001, structural_targets

## 3.6.4 — 2026-11-21
- PyInstaller xml.etree fix
