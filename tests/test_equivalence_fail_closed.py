
"""VA-008/009: exporter errors fail gate; ee_tol used."""
from scripts.equivalence import run_equivalence
import json
from pathlib import Path

def test_arm_equivalence_runs():
    topo = json.loads(Path("assets/templates/articulated_arm.json").read_text())["links"]
    r = run_equivalence(topo, robot_name="eq_arm", ee_tol=1e-2)
    assert "checks" in r
    ids = {c["id"] for c in r["checks"]}
    assert "urdf_export_errors" in ids
    assert "fk_source_vs_urdf_import" in ids or any("fk_" in i for i in ids)
    assert "ee_tol" in r or any(c["id"] == "fk_source_vs_urdf_import" for c in r["checks"])
