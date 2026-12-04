# Changelog

## 3.10.0 — 2026-12-04
### A — Public security
- `RateLimiter` fail-closed; unit tests for origin, public blocklist, burst
- `public_action_blocked` / `origin_allowed` helpers

### B — URDF interop oracle
- `scripts/urdf_oracle.py` structural XML checks (links/joints/parent-child)
- CI gate on articulated_arm export

### C — Material provenance
- Units, methodology, assumptions, source_class on physical materials catalog
- BOM carries materials_provenance

### D — Release artifacts
- Tag release workflow builds Win/Linux/macOS zips and attaches to GitHub Release

