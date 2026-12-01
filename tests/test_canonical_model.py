"""Canonical model structural validation."""
from scripts.canonical_model import (
    validate_canonical_topology,
    topology_to_issues,
    build_export_skeleton,
    SCHEMA_VERSION,
)


def test_empty_model():
    r = validate_canonical_topology([])
    assert r["structural_ok"] is False
    assert r["compatibility_verification"] == "not_tested"
    assert r["error_count"] >= 1


def test_ok_serial():
    topo = [
        {"name": "base", "type": "fixed", "mass": 1.0, "length": 0.1, "radius": 0.05},
        {"name": "link1", "type": "revolute", "parent": "base", "mass": 0.5, "length": 0.3, "radius": 0.03},
    ]
    r = validate_canonical_topology(topo, robot_name="arm")
    assert r["structural_ok"] is True
    assert r["part_count"] == 2
    assert r["schema_version"] == SCHEMA_VERSION


def test_duplicate_name():
    topo = [
        {"name": "a", "mass": 1.0},
        {"name": "a", "mass": 1.0},
    ]
    issues = topology_to_issues(topo)
    assert any(i["code"] == "dup_name" for i in issues)


def test_missing_parent():
    topo = [
        {"name": "base", "mass": 1.0},
        {"name": "link1", "parent": "nope", "mass": 0.2},
    ]
    issues = topology_to_issues(topo)
    assert any(i["code"] == "missing_parent" for i in issues)


def test_nonfinite_mass():
    topo = [{"name": "base", "mass": float("nan")}]
    issues = topology_to_issues(topo)
    assert any(i["code"] == "nonfinite_mass" for i in issues)


def test_export_skeleton():
    topo = [{"name": "base", "mass": 1.0, "type": "fixed"}]
    rep = build_export_skeleton(
        topo, robot_name="r", target_format="urdf", exporter_id="urdf_generator_api"
    )
    assert rep["vortexa_export_report"] == "1.0"
    assert "preserved" in rep
    assert rep["compatibility_verification"] == "not_tested"
