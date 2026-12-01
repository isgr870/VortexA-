"""
VortexA Studio — MuJoCo MJCF exporter with evidence report.

Hierarchy follows declared parent links (not list order alone).
Does not claim a MuJoCo load test unless compatibility_verification is set externally.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple
import xml.etree.ElementTree as ET
from xml.dom import minidom

from scripts.canonical_model import build_export_skeleton, validate_canonical_topology

EXPORTER_ID = "mjcf_export"
EXPORTER_VERSION = "3.7.2"

_JOINT_OK = frozenset({"fixed", "revolute", "continuous", "prismatic"})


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


def _axis_str(link: Dict[str, Any], report: Dict[str, Any], name: str) -> str:
    axis = link.get("axis")
    if isinstance(axis, (list, tuple)) and len(axis) >= 3:
        try:
            x, y, z = float(axis[0]), float(axis[1]), float(axis[2])
            n = (x * x + y * y + z * z) ** 0.5
            if n > 1e-12:
                report["preserved"].append(f"{name}: axis vector")
                return f"{x / n:.6f} {y / n:.6f} {z / n:.6f}"
        except (TypeError, ValueError):
            pass
    if isinstance(axis, str) and axis.lower() in ("x", "y", "z"):
        report["preserved"].append(f"{name}: axis '{axis.lower()}'")
        return {"x": "1 0 0", "y": "0 1 0", "z": "0 0 1"}[axis.lower()]
    report["defaulted"].append(f"{name}: axis defaulted to Z")
    return "0 0 1"


def _find_link(
    links: Sequence[Dict[str, Any]], parent_id: Any
) -> Optional[Dict[str, Any]]:
    if parent_id is None or parent_id == "":
        return None
    for cand in links:
        if cand.get("id") == parent_id or cand.get("name") == parent_id:
            return cand
    if isinstance(parent_id, int) and 0 <= parent_id < len(links):
        return links[parent_id]
    return None


def _children_map(links: Sequence[Dict[str, Any]]) -> Tuple[List[int], Dict[int, List[int]], List[str]]:
    """Return (root_indices, children_by_index, errors)."""
    errors: List[str] = []
    by_name = {str(L.get("name") or f"link_{i}"): i for i, L in enumerate(links)}
    children: Dict[int, List[int]] = {i: [] for i in range(len(links))}
    roots: List[int] = []

    for i, link in enumerate(links):
        parent_id = link.get("parent")
        name = str(link.get("name") or f"link_{i}")
        if parent_id is None or parent_id == "" or parent_id in ("world", "base_world"):
            roots.append(i)
            continue
        parent = _find_link(links, parent_id)
        if parent is None:
            errors.append(f"Unresolved parent '{parent_id}' for '{name}'")
            continue
        pi = links.index(parent) if parent in links else by_name.get(str(parent.get("name")))
        if pi is None:
            errors.append(f"Cannot index parent for '{name}'")
            continue
        if pi == i:
            errors.append(f"Self-parent on '{name}'")
            continue
        children[pi].append(i)

    if not roots and links:
        # fallback: first link as root, reported
        roots = [0]
        errors.append("No explicit root (parent null); using first link as root")

    return roots, children, errors


def generate_mjcf_with_report(
    topology: Sequence[Dict[str, Any]],
    robot_name: str = "vortexa_robot",
) -> Tuple[str, Dict[str, Any]]:
    report = build_export_skeleton(
        topology,
        robot_name=robot_name,
        target_format="mjcf",
        exporter_id=EXPORTER_ID,
        exporter_version=EXPORTER_VERSION,
    )
    report["preserved"] = []
    report["approximated"] = []
    report["defaulted"] = []
    report["unsupported"] = []
    report["warnings"] = list(report.get("warnings") or [])
    report["errors"] = list(report.get("errors") or [])

    if not topology:
        report["structural_ok"] = False
        report["errors"].append("Topology cannot be empty")
        raise ValueError("Topology cannot be empty")

    struct = validate_canonical_topology(topology, robot_name=robot_name)
    report["structural_ok"] = struct["structural_ok"]
    for issue in struct.get("issues") or []:
        if issue.get("level") == "error":
            report["errors"].append(issue["message"])
        else:
            report["warnings"].append(issue["message"])

    links = list(topology)
    roots, children, herr = _children_map(links)
    report["errors"].extend(herr)
    if len(roots) > 1:
        report["warnings"].append(
            f"Multiple roots ({len(roots)}); each attached under worldbody"
        )
        report["preserved"].append("branching: multiple roots under worldbody")
    else:
        report["preserved"].append("hierarchy built from parent fields")

    root = ET.Element("mujoco", model=robot_name)
    ET.SubElement(root, "compiler", angle="radian", coordinate="local")
    ET.SubElement(root, "option", timestep="0.002", gravity="0 0 -9.81")

    default = ET.SubElement(root, "default")
    ET.SubElement(default, "joint", armature="0.01", damping="0.5", limited="true")
    ET.SubElement(
        default, "geom",
        contype="1", conaffinity="1", friction="1 0.5 0.5",
        rgba="0.6 0.65 0.7 1",
    )

    asset = ET.SubElement(root, "asset")
    ET.SubElement(
        asset, "texture", type="skybox", builtin="gradient",
        rgb1="0.3 0.5 0.7", rgb2="0 0 0", width="512", height="512",
    )
    ET.SubElement(
        asset, "texture", name="grid", type="2d", builtin="checker",
        rgb1="0.2 0.2 0.2", rgb2="0.3 0.3 0.3", width="512", height="512",
    )
    ET.SubElement(
        asset, "material", name="grid", texture="grid",
        texrepeat="8 8", reflectance="0.1",
    )

    world = ET.SubElement(root, "worldbody")
    ET.SubElement(
        world, "geom", name="floor", type="plane", size="3 3 0.05", material="grid"
    )
    ET.SubElement(
        world, "light", directional="true",
        pos="0 0 3", dir="0 0 -1", diffuse="0.8 0.8 0.8",
    )

    actuator_specs: List[Dict[str, Any]] = []

    def emit_body(parent_el: ET.Element, idx: int, parent_idx: Optional[int]) -> None:
        link = links[idx]
        name = str(link.get("name") or f"link_{idx}")
        length, len_d = _f(link.get("length"), 0.3)
        radius, rad_d = _f(link.get("radius"), 0.05)
        mass, mass_d = _f(link.get("mass"), 1.0)
        ltype = str(link.get("type") or "revolute")

        if mass_d:
            report["defaulted"].append(f"{name}: mass defaulted")
        else:
            report["preserved"].append(f"{name}: mass")
        if len_d or rad_d:
            report["defaulted"].append(f"{name}: geom size defaulted")
        else:
            report["preserved"].append(f"{name}: cylinder size")

        if parent_idx is None:
            pos = "0 0 0"
        else:
            parent_len, _ = _f(links[parent_idx].get("length"), 0.3)
            origin = link.get("origin") or {}
            if isinstance(origin, dict) and isinstance(origin.get("xyz"), (list, tuple)):
                xyz = origin["xyz"]
                pos = f"{float(xyz[0]):.6f} {float(xyz[1]):.6f} {float(xyz[2]):.6f}"
                report["preserved"].append(f"{name}: body pos from origin.xyz")
            else:
                pos = f"0 0 {parent_len:.6f}"
                report["approximated"].append(
                    f"{name}: body pos at end of parent length (Z)"
                )

        body = ET.SubElement(parent_el, "body", name=name, pos=pos)

        if ltype not in _JOINT_OK and ltype not in ("base", "world"):
            report["defaulted"].append(f"{name}: type '{ltype}' → hinge")
            ltype = "revolute"

        if ltype != "fixed":
            lim = link.get("limit") or {}
            if ltype == "prismatic":
                lo, lo_d = _f(lim.get("lower"), 0.0)
                hi, hi_d = _f(lim.get("upper"), 0.3)
                jtype = "slide"
            else:
                lo, lo_d = _f(lim.get("lower"), -3.1416)
                hi, hi_d = _f(lim.get("upper"), 3.1416)
                jtype = "hinge"
            if lo_d or hi_d:
                report["defaulted"].append(f"{name}: joint range defaulted")
            else:
                report["preserved"].append(f"{name}: joint range")
            axis_vec = _axis_str(link, report, name)
            ET.SubElement(
                body, "joint",
                name=f"{name}_joint",
                type=jtype,
                axis=axis_vec,
                range=f"{lo:.5f} {hi:.5f}",
            )
            effort, eff_d = _f(lim.get("effort"), 50.0)
            if eff_d:
                report["defaulted"].append(f"{name}: actuator effort defaulted")
            actuator_specs.append({"name": name, "effort": effort})
        else:
            report["preserved"].append(f"{name}: fixed (no free joint)")

        # Inertia: input diag or cylinder estimate
        inertia = link.get("inertia")
        if isinstance(inertia, dict) and all(k in inertia for k in ("ixx", "iyy", "izz")):
            try:
                ixx, iyy, izz = float(inertia["ixx"]), float(inertia["iyy"]), float(inertia["izz"])
                report["preserved"].append(f"{name}: diag inertia from input (ixx/iyy/izz)")
                # MuJoCo inertial uses diaginertia; off-diagonals not mapped here
                if any(inertia.get(k) not in (None, 0, 0.0) for k in ("ixy", "ixz", "iyz")):
                    report["unsupported"].append(
                        f"{name}: off-diagonal inertia products not written to MJCF diaginertia"
                    )
            except (TypeError, ValueError):
                ixx = mass * (3 * radius**2 + length**2) / 12.0
                izz = 0.5 * mass * radius**2
                iyy = ixx
                report["approximated"].append(f"{name}: cylinder diag inertia (bad input tensor)")
        else:
            ixx = mass * (3 * radius**2 + length**2) / 12.0
            izz = 0.5 * mass * radius**2
            iyy = ixx
            report["approximated"].append(f"{name}: cylinder diag inertia estimate")

        ET.SubElement(
            body, "inertial",
            pos=f"0 0 {length / 2:.6f}",
            mass=f"{mass:.6f}",
            diaginertia=f"{ixx:.6e} {iyy:.6e} {izz:.6e}",
        )
        report["approximated"].append(f"{name}: geom cylinder (mesh not emitted)")
        if link.get("mesh") or link.get("visual_mesh"):
            report["unsupported"].append(f"{name}: custom mesh not in MJCF")

        ET.SubElement(
            body, "geom",
            name=f"{name}_geom",
            type="cylinder",
            size=f"{radius:.5f} {length / 2:.5f}",
            pos=f"0 0 {length / 2:.6f}",
        )

        for child_i in children.get(idx, []):
            emit_body(body, child_i, idx)

    for r in roots:
        emit_body(world, r, None)

    # TCP site on first root chain leaf (best-effort)
    # skip elaborate leaf search — optional site on last link name
    if links:
        leaf_name = str(links[-1].get("name") or "link")
        report["defaulted"].append("tcp/imu sites not auto-placed on topological leaf (v3.7.2)")

    actuator = ET.SubElement(root, "actuator")
    for spec in actuator_specs:
        name = spec["name"]
        effort = spec["effort"]
        ET.SubElement(
            actuator, "motor",
            name=f"{name}_motor",
            joint=f"{name}_joint",
            gear="1",
            ctrlrange=f"-{effort:.1f} {effort:.1f}",
        )
    report["approximated"].append("actuators: position-free motors with effort ctrlrange")

    report["compatibility_verification"] = "not_tested"
    for key in ("preserved", "approximated", "defaulted", "unsupported"):
        seen = set()
        uniq = []
        for item in report[key]:
            if item not in seen:
                seen.add(item)
                uniq.append(item)
        report[key] = uniq

    rough = ET.tostring(root, encoding="unicode")
    xml = minidom.parseString(rough).toprettyxml(indent="  ")
    return xml, report


def generate_mjcf(
    topology: Sequence[Dict[str, Any]],
    robot_name: str = "vortexa_robot",
) -> str:
    xml, _ = generate_mjcf_with_report(topology, robot_name=robot_name)
    return xml
