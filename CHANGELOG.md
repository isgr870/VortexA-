# Changelog

## 3.12.0 — Pro-grade dual-arm + real material/EE mutation
- Dual-arm humanoid: correct parent graph (both arms + torso); chain_origins shoulder offsets
- Multi-chain visual rebuilds from topology.chain tags if server omits all_chains
- Materials: assign to selected part, recolor mesh immediately (per-link material)
- End effectors: append real tip links (gripper/vacuum/flange/camera) and rebuild viewport
- Server assemble_multi_chain_topology: sequential limb parents under torso

3.11.1 — 2026-12-09
- **Examples fixed:** Status panel lists bundled examples and loads via `load_project` (with token)
- Empty-topology examples fall back to `use_template` / template id
- UI label: Structural Health (not Sim-Ready)

## 3.11.0 — 2026-12-09
- Trust tranche VA-001..010

