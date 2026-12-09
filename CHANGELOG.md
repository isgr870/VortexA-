# Changelog

## 3.11.0 — 2026-12-09
### Trust register tranche (VA-001..009 start)
- **VA-001/002:** Import `generate_mjcf_with_report` and `generate_ros2_package_with_report` in bridge
- **VA-003:** Parent may be numeric index or name; invalid indices rejected
- **VA-004:** `resolve_robot_graph()` normalizes parent_name/parent_index for all consumers
- **VA-005:** Protected actions include release_pack, bom, fabrication_brief, assign_material
- **VA-006:** Protocol tests for MJCF/ROS2/URDF export callables
- **VA-008:** Equivalence fails if URDF/MJCF export reports errors
- **VA-009/010:** Cross-format FK (source vs URDF re-import) uses `ee_tol`
- **VA-020:** Release pack version from VERSION file
- Docs badges/matrix → 3.11.0

