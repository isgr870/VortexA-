"""URDF → VortexA topology importer (supported subset) with loss report."""
from __future__ import annotations
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Tuple


def _f(s, default=0.0):
    try:
        return float(s)
    except Exception:
        return default


def parse_urdf(urdf_text: str) -> Dict[str, Any]:
    """Parse URDF XML into topology + import_report of preserved/dropped fields."""
    text = (urdf_text or "").strip()
    if not text.startswith("<"):
        raise ValueError("URDF must be XML starting with <robot>")
    root = ET.fromstring(text)
    if root.tag != "robot":
        raise ValueError("Root element must be <robot>")
    robot_name = root.attrib.get("name") or "imported_robot"
    report = {
        "preserved": [],
        "approximated": [],
        "unsupported": [],
        "warnings": [],
    }

    link_map: Dict[str, Dict[str, Any]] = {}
    for link in root.findall("link"):
        name = link.attrib.get("name") or "link"
        mass = 1.0
        inertia = None
        com = None
        inertial = link.find("inertial")
        if inertial is not None:
            m = inertial.find("mass")
            if m is not None:
                mass = _f(m.attrib.get("value"), 1.0)
                report["preserved"].append(f"{name}: mass")
            iner = inertial.find("inertia")
            if iner is not None:
                inertia = {
                    "ixx": _f(iner.attrib.get("ixx"), 0.01),
                    "iyy": _f(iner.attrib.get("iyy"), 0.01),
                    "izz": _f(iner.attrib.get("izz"), 0.01),
                    "ixy": _f(iner.attrib.get("ixy"), 0.0),
                    "ixz": _f(iner.attrib.get("ixz"), 0.0),
                    "iyz": _f(iner.attrib.get("iyz"), 0.0),
                }
                report["preserved"].append(f"{name}: inertia tensor")
            origin = inertial.find("origin")
            if origin is not None and origin.attrib.get("xyz"):
                xyz = [_f(x) for x in origin.attrib.get("xyz", "0 0 0").split()]
                if len(xyz) >= 3:
                    com = {"x": xyz[0], "y": xyz[1], "z": xyz[2]}
                    report["preserved"].append(f"{name}: CoM origin")
        length, radius = 0.2, 0.05
        visual = link.find("visual")
        if visual is not None:
            geom = visual.find("geometry")
            if geom is not None:
                cyl = geom.find("cylinder")
                box = geom.find("box")
                sphere = geom.find("sphere")
                mesh = geom.find("mesh")
                if cyl is not None:
                    length = _f(cyl.attrib.get("length"), 0.2)
                    radius = _f(cyl.attrib.get("radius"), 0.05)
                    report["preserved"].append(f"{name}: cylinder visual")
                elif box is not None:
                    size = [_f(x) for x in (box.attrib.get("size") or "0.1 0.1 0.2").split()]
                    if len(size) >= 3:
                        length = size[2]
                        radius = max(size[0], size[1]) / 2
                    report["approximated"].append(f"{name}: box → length/radius proxy")
                elif sphere is not None:
                    radius = _f(sphere.attrib.get("radius"), 0.05)
                    length = radius * 2
                    report["approximated"].append(f"{name}: sphere → length/radius proxy")
                elif mesh is not None:
                    report["unsupported"].append(f"{name}: mesh geometry not imported into topology")
        entry = {
            "name": name,
            "type": "fixed",
            "length": length,
            "radius": radius,
            "mass": mass,
            "axis": "z",
            "limit": {"lower": -3.14, "upper": 3.14, "effort": 50, "velocity": 2},
        }
        if inertia:
            entry["inertia"] = inertia
        if com:
            entry["com"] = com
        link_map[name] = entry

    joints = []
    for j in root.findall("joint"):
        jtype = (j.attrib.get("type") or "fixed").lower()
        parent_el = j.find("parent")
        child_el = j.find("child")
        parent = parent_el.attrib.get("link") if parent_el is not None else None
        child = child_el.attrib.get("link") if child_el is not None else None
        axis = "z"
        axis_el = j.find("axis")
        axis_vec = None
        if axis_el is not None:
            xyz = [_f(x) for x in (axis_el.attrib.get("xyz") or "0 0 1").split()]
            if len(xyz) >= 3:
                axis_vec = xyz
                if abs(xyz[0]) > 0.5:
                    axis = "x"
                elif abs(xyz[1]) > 0.5:
                    axis = "y"
                else:
                    axis = "z"
                report["preserved"].append(f"joint {j.attrib.get('name')}: axis")
        lim = {"lower": -3.14, "upper": 3.14, "effort": 50.0, "velocity": 2.0}
        limit_el = j.find("limit")
        if limit_el is not None:
            lim["lower"] = _f(limit_el.attrib.get("lower"), -3.14)
            lim["upper"] = _f(limit_el.attrib.get("upper"), 3.14)
            lim["effort"] = _f(limit_el.attrib.get("effort"), 50)
            lim["velocity"] = _f(limit_el.attrib.get("velocity"), 2)
            report["preserved"].append(f"joint {j.attrib.get('name')}: limits")
        if j.find("mimic") is not None:
            report["unsupported"].append(f"joint {j.attrib.get('name')}: mimic not imported")
        joints.append(
            {
                "name": j.attrib.get("name"),
                "type": jtype,
                "parent": parent,
                "child": child,
                "axis": axis,
                "axis_xyz": axis_vec,
                "limit": lim,
            }
        )

    # Apply joint info onto child links; build ordered list from joint tree when possible
    child_to_joint = {j["child"]: j for j in joints if j.get("child")}
    for name, link in link_map.items():
        j = child_to_joint.get(name)
        if j:
            link["type"] = j["type"] if j["type"] in ("fixed", "revolute", "continuous", "prismatic") else "revolute"
            link["parent"] = j["parent"]
            link["axis"] = j["axis"]
            if j.get("axis_xyz"):
                link["axis_xyz"] = j["axis_xyz"]
            link["limit"] = j["limit"]

    # Order: roots first then children
    ordered: List[Dict[str, Any]] = []
    seen = set()
    roots = [n for n, L in link_map.items() if not L.get("parent") or L.get("parent") not in link_map]
    if not roots:
        roots = list(link_map.keys())[:1]

    def visit(n):
        if n in seen or n not in link_map:
            return
        seen.add(n)
        ordered.append(link_map[n])
        for j in joints:
            if j.get("parent") == n and j.get("child"):
                visit(j["child"])

    for r in roots:
        visit(r)
    for n in link_map:
        if n not in seen:
            ordered.append(link_map[n])
            report["warnings"].append(f"Link {n} not connected in joint tree — appended")

    report["message"] = (
        f"Imported {len(ordered)} links / {len(joints)} joints. "
        "Supported subset only; see unsupported list."
    )
    return {
        "name": robot_name,
        "links": ordered,
        "message": report["message"],
        "import_report": report,
    }
