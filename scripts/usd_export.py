"""
VortexA USDA structural export with evidence report.

Emits hierarchy + mass + cube proxies. Joints are metadata comments unless
UsdPhysics joint schemas are explicitly implemented (not in this version).
Not Isaac-verified by generation alone.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from scripts.canonical_model import build_export_skeleton, validate_canonical_topology

EXPORTER_ID = "usd_export"
EXPORTER_VERSION = "3.8.0"


def _f(x: Any, default: float) -> Tuple[float, bool]:
    if x is None:
        return float(default), True
    try:
        v = float(x)
        if v != v or abs(v) == float("inf"):
            return float(default), True
        return v, False
    except (TypeError, ValueError):
        return float(default), True


def _find_parent_index(links: Sequence[Dict[str, Any]], link: Dict[str, Any], i: int) -> Optional[int]:
    parent_id = link.get("parent")
    if parent_id is None or parent_id == "":
        return None
    for j, cand in enumerate(links):
        if cand.get("id") == parent_id or cand.get("name") == parent_id:
            return j
    if isinstance(parent_id, int) and 0 <= parent_id < len(links):
        return parent_id
    return None


def export_usd_with_report(
    topology: Sequence[Dict[str, Any]],
    robot_name: str = "vortexa_robot",
    out_dir: Optional[Path] = None,
    sensors: Optional[List[Dict[str, Any]]] = None,
) -> Tuple[Path, Dict[str, Any]]:
    report = build_export_skeleton(
        list(topology),
        robot_name=robot_name,
        target_format="usda",
        exporter_id=EXPORTER_ID,
        exporter_version=EXPORTER_VERSION,
    )
    report["preserved"] = []
    report["approximated"] = []
    report["defaulted"] = []
    report["unsupported"] = [
        "UsdPhysics joint primitives not emitted — joints as comments only",
        "Mesh geometry not emitted — cube proxies only",
        "Isaac/Omniverse import not verified by this exporter",
    ]
    report["warnings"] = list(report.get("warnings") or [])
    report["errors"] = list(report.get("errors") or [])

    out_dir = Path(out_dir or Path("urdf"))
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{robot_name}.usda"
    links = list(topology or [])
    sensors = sensors or []

    if not links:
        report["structural_ok"] = False
        report["errors"].append("Empty topology")
        path.write_text("#usda 1.0\n# empty\n", encoding="utf-8")
        return path, report

    struct = validate_canonical_topology(links, robot_name=robot_name)
    report["structural_ok"] = struct["structural_ok"]
    for issue in struct.get("issues") or []:
        if issue.get("level") == "error":
            report["errors"].append(issue["message"])
        else:
            report["warnings"].append(issue["message"])

    # upAxis Z to match VortexA canonical default (was Y — documented fix)
    report["preserved"].append("upAxis set to Z (canonical model default)")
    report["approximated"].append("Previous exports used Y-up; consumers may need reorient")

    bodies: List[str] = []
    joint_comments: List[str] = [
        "# Joint metadata only — not UsdPhysics joint schemas",
    ]

    for i, link in enumerate(links):
        name = str(link.get("name") or f"link_{i}").replace(" ", "_")
        length, len_d = _f(link.get("length"), 0.2)
        radius, rad_d = _f(link.get("radius"), 0.05)
        mass, mass_d = _f(link.get("mass"), 1.0)
        ltype = str(link.get("type") or "revolute")
        axis = (link.get("axis") or "z")
        if isinstance(axis, str):
            axis = axis.lower()
        lim = link.get("limit") or {}
        lo, _ = _f(lim.get("lower"), -3.14)
        hi, _ = _f(lim.get("upper"), 3.14)
        effort, _ = _f(lim.get("effort"), 50.0)

        if mass_d:
            report["defaulted"].append(f"{name}: mass")
        else:
            report["preserved"].append(f"{name}: mass")
        if len_d or rad_d:
            report["defaulted"].append(f"{name}: size")

        pi = _find_parent_index(links, link, i)
        if pi is None and i > 0 and link.get("parent"):
            report["errors"].append(f"{name}: unresolved parent '{link.get('parent')}'")
            tz = 0.0
        elif pi is None:
            tz = 0.0
        else:
            parent_len, _ = _f(links[pi].get("length"), 0.2)
            tz = parent_len
            report["preserved"].append(f"{name}: parent ref → translate Z by parent length")

        size = max(radius * 2, 0.02)
        scale_z = max(length / size, 0.5)
        half = length / 2.0
        report["approximated"].append(f"{name}: Cube visual/collision proxy for cylinder-ish link")

        bodies.append(
            f"""
    def Xform "{name}" (
        prepend apiSchemas = ["PhysicsRigidBodyAPI", "PhysicsMassAPI", "PhysicsCollisionAPI"]
    ) {{
        float3 xformOp:translate = (0, 0, {tz:.5f})
        uniform token[] xformOpOrder = ["xformOp:translate"]
        float physics:mass = {mass:.6f}
        def Cube "visual" {{
            float size = {size:.4f}
            float3 xformOp:scale = (1, 1, {scale_z:.4f})
            float3 xformOp:translate = (0, 0, {half:.5f})
            uniform token[] xformOpOrder = ["xformOp:translate", "xformOp:scale"]
        }}
        def Cube "collision" (
            prepend apiSchemas = ["PhysicsCollisionAPI"]
        ) {{
            float size = {size:.4f}
            float3 xformOp:scale = (1, 1, {scale_z:.4f})
            float3 xformOp:translate = (0, 0, {half:.5f})
            uniform token[] xformOpOrder = ["xformOp:translate", "xformOp:scale"]
        }}
    }}"""
        )
        if ltype != "fixed":
            joint_comments.append(
                f"# Joint {name}: type={ltype} axis={axis} range=[{lo:.3f},{hi:.3f}] effort={effort:.1f}"
            )

    sensor_blocks: List[str] = []
    for s in sensors:
        sn = str(s.get("name") or "sensor").replace(" ", "_")
        st = s.get("type") or "imu"
        xyz = s.get("xyz") or [0, 0, 0]
        sensor_blocks.append(
            f"""
    def Xform "{sn}" {{
        float3 xformOp:translate = ({float(xyz[0]):.4f}, {float(xyz[1]):.4f}, {float(xyz[2]):.4f})
        uniform token[] xformOpOrder = ["xformOp:translate"]
        custom string sensor:type = "{st}"
    }}"""
        )

    content = f"""#usda 1.0
(
    defaultPrim = "Robot"
    metersPerUnit = 1
    upAxis = "Z"
    doc = "VortexA Studio {EXPORTER_VERSION} structural USDA — NOT Isaac-verified; joints as comments only"
)

def Xform "Robot" (
    kind = "component"
)
{{
    def Xform "base_link"
    {{{''.join(bodies)}{''.join(sensor_blocks)}
    }}
}}

{chr(10).join(joint_comments)}
"""
    path.write_text(content, encoding="utf-8")
    report["compatibility_verification"] = "not_tested"
    for key in ("preserved", "approximated", "defaulted", "unsupported"):
        seen = set()
        uniq = []
        for item in report[key]:
            if item not in seen:
                seen.add(item)
                uniq.append(item)
        report[key] = uniq
    return path, report


def export_usd(
    topology: List[Dict[str, Any]],
    robot_name: str = "vortexa_robot",
    out_dir: Optional[Path] = None,
    sensors: Optional[List[Dict[str, Any]]] = None,
) -> Path:
    path, _ = export_usd_with_report(topology, robot_name=robot_name, out_dir=out_dir, sensors=sensors)
    return path
