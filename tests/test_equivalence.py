
"""Topology ↔ URDF invariant checks."""
from scripts.equivalence import run_equivalence, topology_total_mass


def test_arm_equivalence_passes():
    topo = [
        {"name": "base", "type": "fixed", "mass": 1.0, "length": 0.1, "radius": 0.05},
        {
            "name": "j1",
            "type": "revolute",
            "parent": "base",
            "mass": 0.5,
            "length": 0.3,
            "radius": 0.03,
            "limit": {"lower": -1.0, "upper": 1.0, "effort": 10, "velocity": 1},
            "axis": "z",
        },
        {
            "name": "j2",
            "type": "revolute",
            "parent": "j1",
            "mass": 0.4,
            "length": 0.25,
            "radius": 0.03,
            "limit": {"lower": -1.2, "upper": 1.2, "effort": 10, "velocity": 1},
            "axis": "z",
        },
    ]
    r = run_equivalence(topo, robot_name="eq_arm")
    assert r["passed"] is True
    assert abs(topology_total_mass(topo) - 1.9) < 1e-9
    assert len(r["fk_samples"]) >= 2
    ids = {c["id"] for c in r["checks"]}
    assert "mass_sum" in ids
    assert "joint_limits" in ids


def test_empty_fails():
    r = run_equivalence([])
    assert r["passed"] is False
