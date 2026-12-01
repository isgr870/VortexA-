
from scripts.urdf_generator_api import generate_urdf_with_report
from scripts.urdf_import import parse_urdf
from scripts.equivalence import topology_total_mass

def test_mass_roundtrip():
    topo = [
        {"name": "base", "type": "fixed", "mass": 2.0, "length": 0.1, "radius": 0.05},
        {
            "name": "l1", "type": "revolute", "parent": "base", "mass": 0.75,
            "length": 0.4, "radius": 0.03,
            "limit": {"lower": -1, "upper": 1, "effort": 20, "velocity": 1},
            "inertia": {"ixx": 0.01, "iyy": 0.02, "izz": 0.03, "ixy": 0, "ixz": 0, "iyz": 0},
        },
    ]
    xml, _ = generate_urdf_with_report(topo, robot_name="rt")
    parsed = parse_urdf(xml)
    assert "import_report" in parsed
    m0 = topology_total_mass(topo)
    m1 = topology_total_mass(parsed["links"])
    assert abs(m0 - m1) < 1e-6
    # inertia preserved on l1
    l1 = next(x for x in parsed["links"] if x["name"] == "l1")
    assert "inertia" in l1
    assert abs(l1["inertia"]["izz"] - 0.03) < 1e-9
