
from scripts.usd_export import export_usd_with_report
from pathlib import Path
import tempfile

def test_usd_report_honest():
    topo = [
        {"name": "base", "type": "fixed", "mass": 1.0, "length": 0.1, "radius": 0.05},
        {"name": "l1", "type": "revolute", "parent": "base", "mass": 0.5, "length": 0.3, "radius": 0.03},
    ]
    with tempfile.TemporaryDirectory() as d:
        path, report = export_usd_with_report(topo, robot_name="u", out_dir=Path(d))
        text = path.read_text()
        assert "upAxis = \"Z\"" in text or 'upAxis = "Z"' in text
        assert "NOT Isaac-verified" in text or "not Isaac" in text.lower() or "comments only" in text.lower()
        assert report["compatibility_verification"] == "not_tested"
        assert any("joint" in u.lower() for u in report["unsupported"])
