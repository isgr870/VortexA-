"""URDF generator evidence report."""
from scripts.urdf_generator_api import generate_urdf_with_report


def test_report_has_sections():
    topo = [
        {"name": "base", "type": "fixed", "mass": 2.0, "length": 0.1, "radius": 0.05},
        {
            "name": "link1",
            "type": "revolute",
            "parent": "base",
            "mass": 0.8,
            "length": 0.4,
            "radius": 0.03,
            "limit": {"lower": -1.5, "upper": 1.5, "effort": 40, "velocity": 1.2},
            "axis": "z",
        },
    ]
    xml, report = generate_urdf_with_report(topo, robot_name="test_arm")
    assert "<robot name=\"test_arm\">" in xml
    assert report["target_format"] == "urdf"
    assert report["compatibility_verification"] == "not_tested"
    assert any("mass" in p for p in report["preserved"])
    assert report["structural_ok"] is True


def test_no_silent_parent():
    topo = [
        {"name": "base", "mass": 1.0},
        {"name": "orphan", "parent": "ghost", "mass": 0.5, "type": "revolute"},
    ]
    xml, report = generate_urdf_with_report(topo, robot_name="bad")
    assert any("Unresolved parent" in e for e in report["errors"])
    assert "ghost_to_orphan" not in xml and "base_to_orphan" not in xml


def test_preserves_inertia_tensor():
    topo = [
        {
            "name": "base",
            "mass": 1.0,
            "length": 0.2,
            "radius": 0.05,
            "inertia": {"ixx": 0.1, "iyy": 0.2, "izz": 0.3, "ixy": 0, "ixz": 0, "iyz": 0},
        }
    ]
    xml, report = generate_urdf_with_report(topo, robot_name="inert")
    assert "ixx=\"0.10000000\"" in xml or "ixx=\"0.1" in xml
    assert any("inertia tensor" in p for p in report["preserved"])
