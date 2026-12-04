
"""Lightweight URDF structural oracle (no ROS install required)."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Any, Dict, List


def check_urdf_xml(urdf_text: str) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    text = (urdf_text or "").strip()
    if not text.startswith("<"):
        return {"ok": False, "errors": ["Not XML"], "warnings": [], "stats": {}}
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return {"ok": False, "errors": [f"ParseError: {e}"], "warnings": [], "stats": {}}
    if root.tag != "robot":
        errors.append(f"Root is <{root.tag}>, expected <robot>")
    links = root.findall("link")
    joints = root.findall("joint")
    if not links:
        errors.append("No <link> elements")
    names = [l.get("name") for l in links]
    if len(names) != len(set(names)):
        errors.append("Duplicate link names")
    jnames = [j.get("name") for j in joints]
    if len(jnames) != len(set([n for n in jnames if n])):
        warnings.append("Duplicate or missing joint names")
    for j in joints:
        p = j.find("parent")
        c = j.find("child")
        if p is None or c is None:
            errors.append(f"Joint {j.get('name')} missing parent/child")
        else:
            pl, cl = p.get("link"), c.get("link")
            if pl not in names:
                errors.append(f"Joint parent link missing: {pl}")
            if cl not in names:
                errors.append(f"Joint child link missing: {cl}")
    for link in links:
        inertial = link.find("inertial")
        if inertial is None:
            warnings.append(f"Link {link.get('name')} has no inertial")
        else:
            m = inertial.find("mass")
            if m is None or m.get("value") is None:
                warnings.append(f"Link {link.get('name')} missing mass")
    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "stats": {"links": len(links), "joints": len(joints), "robot_name": root.get("name")},
        "compatibility_verification": "structural_xml_only",
    }
