
"""VA-003 parent index + resolve_robot_graph."""
import json
from pathlib import Path
from scripts.canonical_model import topology_to_issues, resolve_robot_graph, validate_canonical_topology

def test_numeric_parent_index_ok():
    topo = [
        {"name": "base", "type": "fixed", "mass": 1.0},
        {"name": "link1", "type": "revolute", "parent": 0, "mass": 0.5, "length": 0.3, "radius": 0.03},
    ]
    issues = topology_to_issues(topo)
    errs = [i for i in issues if i["level"] == "error"]
    assert not errs, errs

def test_bad_parent_index_fails():
    topo = [
        {"name": "base", "type": "fixed", "mass": 1.0},
        {"name": "link1", "type": "revolute", "parent": 99, "mass": 0.5},
    ]
    issues = topology_to_issues(topo)
    assert any(i["code"] == "bad_parent_index" for i in issues)

def test_arm_template_validates():
    topo = json.loads(Path("assets/templates/articulated_arm.json").read_text())["links"]
    r = validate_canonical_topology(topo)
    assert r["structural_ok"], r

def test_resolve_graph():
    topo = [
        {"name": "base", "type": "fixed", "mass": 1.0},
        {"name": "l1", "type": "revolute", "parent": 0, "mass": 0.4},
    ]
    g = resolve_robot_graph(topo)
    assert g["structural_ok"]
    assert g["links"][1]["parent_name"] == "base"
    assert g["links"][1]["parent_index"] == 0
