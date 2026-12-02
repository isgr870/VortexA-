
from scripts.ros2_export import generate_ros2_package_with_report

def test_ros2_no_hardcoded_only_path():
    topo = [{"name": "base", "type": "fixed", "mass": 1.0, "length": 0.1, "radius": 0.05}]
    files, report = generate_ros2_package_with_report(
        topo, robot_name="arm", maintainer_email="dev@example.com", maintainer_name="Dev"
    )
    assert "package.xml" in files
    assert "dev@example.com" in files["package.xml"]
    assert "user@vortexa.local" not in files["package.xml"]
    assert "EXPORT_REPORT.md" in files
    assert report["compatibility_verification"] == "not_tested"
    assert any("ros2_control" in u for u in report["unsupported"])
