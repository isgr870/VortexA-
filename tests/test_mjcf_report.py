"""MJCF hierarchy + evidence report."""
from scripts.mjcf_export import generate_mjcf_with_report


def test_serial_parent_chain():
    topo = [
        {"name": "base", "type": "fixed", "mass": 1.0, "length": 0.1, "radius": 0.05},
        {"name": "l1", "type": "revolute", "parent": "base", "mass": 0.5, "length": 0.3, "radius": 0.03},
        {"name": "l2", "type": "revolute", "parent": "l1", "mass": 0.4, "length": 0.25, "radius": 0.03},
    ]
    xml, report = generate_mjcf_with_report(topo, robot_name="arm")
    assert 'model="arm"' in xml or "model='arm'" in xml or 'model="arm"' in xml
    assert "body" in xml
    assert report["target_format"] == "mjcf"
    assert report["compatibility_verification"] == "not_tested"
    assert any("hierarchy" in p or "parent" in p for p in report["preserved"])


def test_branching_two_children():
    topo = [
        {"name": "torso", "type": "fixed", "mass": 2.0, "length": 0.2, "radius": 0.08},
        {"name": "left", "type": "revolute", "parent": "torso", "mass": 0.5, "length": 0.3, "radius": 0.03},
        {"name": "right", "type": "revolute", "parent": "torso", "mass": 0.5, "length": 0.3, "radius": 0.03},
    ]
    xml, report = generate_mjcf_with_report(topo, robot_name="dual")
    assert xml.count('name="left"') >= 1
    assert xml.count('name="right"') >= 1
    # both should appear as bodies
    assert "left" in xml and "right" in xml


def test_unresolved_parent_reported():
    topo = [
        {"name": "base", "mass": 1.0, "type": "fixed"},
        {"name": "bad", "parent": "missing", "mass": 0.3, "type": "revolute"},
    ]
    xml, report = generate_mjcf_with_report(topo, robot_name="x")
    assert any("Unresolved parent" in e for e in report["errors"])
