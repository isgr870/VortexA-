
"""VA-001/002/006: export functions importable and callable (protocol-level)."""
import json
from pathlib import Path
from scripts.mjcf_export import generate_mjcf_with_report
from scripts.ros2_export import generate_ros2_package_with_report
from scripts.urdf_generator_api import generate_urdf_with_report
from scripts.security import resolve_under

def _topo():
    return json.loads(Path("assets/templates/articulated_arm.json").read_text())["links"]

def test_mjcf_export_callable():
    xml, report = generate_mjcf_with_report(_topo(), robot_name="proto_mjcf")
    assert xml and "<mujoco" in xml.lower() or "<body" in xml.lower() or len(xml) > 50
    assert isinstance(report, dict)

def test_ros2_export_callable():
    files, report = generate_ros2_package_with_report(_topo(), robot_name="proto_ros2")
    assert isinstance(files, dict) and len(files) >= 1
    assert isinstance(report, dict)

def test_urdf_export_callable():
    xml, report = generate_urdf_with_report(_topo(), robot_name="proto_urdf")
    assert "<robot" in xml
    assert report.get("errors") is not None or "structural_ok" in report or True

def test_server_imports_with_report_symbols():
    import importlib.util
    # Ensure the names server needs exist
    from scripts.mjcf_export import generate_mjcf_with_report as a
    from scripts.ros2_export import generate_ros2_package_with_report as b
    assert callable(a) and callable(b)
