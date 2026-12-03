
from pathlib import Path
import tempfile
from scripts.release_pack import build_release_pack

def test_release_pack_writes_manifest():
    topo = [
        {"name": "base", "type": "fixed", "mass": 1.0, "length": 0.1, "radius": 0.05},
        {"name": "l1", "type": "revolute", "parent": "base", "mass": 0.5, "length": 0.3, "radius": 0.03,
         "limit": {"lower": -1, "upper": 1, "effort": 10, "velocity": 1}},
    ]
    with tempfile.TemporaryDirectory() as d:
        man = build_release_pack(topo, robot_name="packbot", out_dir=Path(d))
        assert man["vortexa_release_pack"] == "1.0"
        assert (Path(d) / "MANIFEST.json").is_file()
        assert (Path(d) / "packbot.urdf").is_file()
        assert (Path(d) / "equivalence.json").is_file()
        assert (Path(d) / "packbot.bom.md").is_file()
