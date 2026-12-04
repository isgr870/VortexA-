
from scripts.urdf_generator_api import generate_urdf_with_report
from scripts.urdf_oracle import check_urdf_xml
import json
from pathlib import Path

def test_oracle_on_arm_template():
    topo = json.loads(Path("assets/templates/articulated_arm.json").read_text())["links"]
    xml, _ = generate_urdf_with_report(topo, robot_name="oracle_arm")
    r = check_urdf_xml(xml)
    assert r["ok"], r["errors"]
    assert r["stats"]["links"] >= 1

def test_oracle_rejects_garbage():
    r = check_urdf_xml("not xml")
    assert not r["ok"]
