"""BOM and fabrication brief."""
from scripts.bom_fabricator import build_bom, fabrication_brief, bom_markdown


def _arm():
    return [
        {"name": "base", "type": "fixed", "mass": 2.0, "length": 0.12, "radius": 0.08, "material": "steel"},
        {
            "name": "link1",
            "type": "revolute",
            "parent": "base",
            "mass": 0.6,
            "length": 0.35,
            "radius": 0.03,
            "material": "aluminum",
            "limit": {"lower": -1.5, "upper": 1.5, "effort": 20, "velocity": 1},
        },
        {
            "name": "link2",
            "type": "revolute",
            "parent": "link1",
            "length": 0.3,
            "radius": 0.025,
            "material": "carbon",
            "limit": {"effort": 8},
        },
    ]


def test_bom_totals_and_materials():
    bom = build_bom(_arm(), robot_name="demo")
    assert bom["part_count"] == 3
    assert bom["joint_count"] == 2
    assert bom["total_mass_kg"] > 2.0
    ids = {x["material_id"] for x in bom["items"]}
    assert "steel_mild" in ids
    assert "aluminum_6061" in ids
    assert "carbon_fiber_laminate" in ids
    assert bom["items"][1]["actuator_hint"]


def test_fabrication_brief():
    brief = fabrication_brief(_arm(), robot_name="demo")
    assert brief["summary"]["actuated_joints"] == 2
    assert "bom" in brief
    assert brief["next_creative_steps"]


def test_markdown():
    md = bom_markdown(build_bom(_arm(), robot_name="demo"))
    assert "BOM" in md and "link1" in md


def test_hardware_estimates_present():
    bom = build_bom(_arm(), robot_name="demo")
    assert bom.get("hardware_estimates")
    assert bom["hardware_estimates"][0]["qty_hint"] >= 2
