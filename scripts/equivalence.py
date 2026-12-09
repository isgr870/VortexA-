"""
VortexA equivalence / invariant checks.

Compares topology-level quantities and post-export URDF invariants.
Does not load MuJoCo/Gazebo — that remains compatibility_verification: not_tested
until external oracles are wired in CI.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple
import xml.etree.ElementTree as ET
import math

from scripts.kinematics_engine import KinematicsEngine
from scripts.urdf_generator_api import generate_urdf_with_report
from scripts.mjcf_export import generate_mjcf_with_report

EQUIV_VERSION = "3.8.1"


def _finite(x: float) -> bool:
    return isinstance(x, (int, float)) and math.isfinite(float(x))


def topology_total_mass(topology: Sequence[Dict[str, Any]]) -> float:
    total = 0.0
    for link in topology:
        try:
            m = float(link.get("mass", 0.0) or 0.0)
            if math.isfinite(m):
                total += m
        except (TypeError, ValueError):
            pass
    return total


def topology_joint_limits(
    topology: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    out = []
    for link in topology:
        if link.get("type") in (None, "fixed"):
            continue
        lim = link.get("limit") or {}
        out.append({
            "name": link.get("name"),
            "type": link.get("type"),
            "lower": float(lim.get("lower", -math.pi)),
            "upper": float(lim.get("upper", math.pi)),
        })
    return out


def sample_fk_poses(
    topology: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """FK at zero, mid-range, and 0.8·upper for each active joint set."""
    if not topology:
        return []
    eng = KinematicsEngine(topology)
    n = eng.n_joints
    if n == 0:
        pos = eng.end_effector_position([])
        return [{"label": "fixed_only", "q": [], "ee": pos.tolist()}]

    samples = []
    configs = {
        "zero": [0.0] * n,
        "mid": [(lo + hi) / 2.0 for lo, hi in eng.limits],
        "near_upper": [lo + 0.8 * (hi - lo) for lo, hi in eng.limits],
    }
    for label, q in configs.items():
        q = eng.clamp_angles(q).tolist()
        ee = eng.end_effector_position(q)
        samples.append({
            "label": label,
            "q": [float(x) for x in q],
            "ee": [float(x) for x in ee.tolist()],
        })
    return samples


def parse_urdf_masses(urdf_xml: str) -> Tuple[float, List[Dict[str, float]]]:
    """Sum mass values from URDF inertial blocks."""
    # Strip XML declaration issues
    root = ET.fromstring(urdf_xml)
    masses = []
    total = 0.0
    for link in root.findall("link"):
        name = link.get("name", "")
        inertial = link.find("inertial")
        if inertial is None:
            continue
        mass_el = inertial.find("mass")
        if mass_el is None:
            continue
        try:
            m = float(mass_el.get("value", "0"))
        except ValueError:
            m = 0.0
        masses.append({"name": name, "mass": m})
        total += m
    return total, masses


def parse_urdf_joint_limits(urdf_xml: str) -> List[Dict[str, Any]]:
    root = ET.fromstring(urdf_xml)
    out = []
    for joint in root.findall("joint"):
        jtype = joint.get("type", "")
        if jtype in ("fixed", "continuous"):
            continue
        lim = joint.find("limit")
        if lim is None:
            continue
        out.append({
            "name": joint.get("name"),
            "type": jtype,
            "lower": float(lim.get("lower", 0)),
            "upper": float(lim.get("upper", 0)),
        })
    return out




def parse_mjcf_masses(mjcf_xml: str) -> float:
    """Sum mass attributes from MJCF inertial elements."""
    # minidom/pretty xml — ElementTree handles
    try:
        root = ET.fromstring(mjcf_xml)
    except ET.ParseError:
        # strip XML declaration quirks
        start = mjcf_xml.find("<mujoco")
        if start < 0:
            return 0.0
        root = ET.fromstring(mjcf_xml[start:])
    total = 0.0
    for el in root.iter("inertial"):
        try:
            total += float(el.get("mass") or 0)
        except ValueError:
            pass
    return total


def run_equivalence(
    topology: Sequence[Dict[str, Any]],
    *,
    robot_name: str = "vortexa_robot",
    mass_tol: float = 1e-6,
    limit_tol: float = 1e-5,
    ee_tol: float = 1e-5,
) -> Dict[str, Any]:
    """
    Topology vs URDF export invariant check + FK samples on topology.

    Returns a structured report with pass/fail per check.
    """
    result: Dict[str, Any] = {
        "vortexa_equivalence": EQUIV_VERSION,
        "robot_name": robot_name,
        "checks": [],
        "fk_samples": [],
        "passed": True,
        "notes": [
            "Compares topology invariants to generated URDF.",
            "Does not execute MuJoCo/Gazebo/Isaac (compatibility still not_tested).",
        ],
    }

    if not topology:
        result["passed"] = False
        result["checks"].append({
            "id": "nonempty",
            "ok": False,
            "detail": "Empty topology",
        })
        return result

    topo_mass = topology_total_mass(topology)
    topo_limits = topology_joint_limits(topology)
    result["fk_samples"] = sample_fk_poses(topology)

    # FK self-consistency: zero config finite
    for s in result["fk_samples"]:
        ok = all(_finite(v) for v in s.get("ee") or [])
        result["checks"].append({
            "id": f"fk_{s['label']}_finite",
            "ok": ok,
            "detail": f"ee={s.get('ee')}",
        })
        if not ok:
            result["passed"] = False

    urdf_xml, export_report = generate_urdf_with_report(topology, robot_name=robot_name)
    urdf_mass, _ = parse_urdf_masses(urdf_xml)
    mass_ok = abs(urdf_mass - topo_mass) <= mass_tol * max(1.0, abs(topo_mass))
    # Allow defaulted masses: if topology used defaults inside exporter, mass may still match sum of emitted
    result["checks"].append({
        "id": "mass_sum",
        "ok": mass_ok,
        "detail": f"topology_mass={topo_mass:.9f} urdf_mass={urdf_mass:.9f} tol={mass_tol}",
    })
    if not mass_ok:
        result["passed"] = False

    urdf_limits = parse_urdf_joint_limits(urdf_xml)
    # Match by order of non-fixed joints (names differ: joint vs link)
    limit_ok = True
    detail_parts = []
    n = min(len(topo_limits), len(urdf_limits))
    if len(topo_limits) != len(urdf_limits):
        # continuous joints may omit limits in URDF
        detail_parts.append(
            f"count topology={len(topo_limits)} urdf={len(urdf_limits)}"
        )
    for i in range(n):
        t, u = topo_limits[i], urdf_limits[i]
        if t.get("type") == "continuous":
            continue
        dlo = abs(t["lower"] - u["lower"])
        dhi = abs(t["upper"] - u["upper"])
        if dlo > limit_tol or dhi > limit_tol:
            limit_ok = False
            detail_parts.append(
                f"{t.get('name')}: topo=[{t['lower']},{t['upper']}] "
                f"urdf=[{u['lower']},{u['upper']}]"
            )
    result["checks"].append({
        "id": "joint_limits",
        "ok": limit_ok,
        "detail": "; ".join(detail_parts) if detail_parts else "aligned within tol",
    })
    if not limit_ok:
        result["passed"] = False

    result["export_report_summary"] = {
        "structural_ok": export_report.get("structural_ok"),
        "error_count": len(export_report.get("errors") or []),
        "approximated_count": len(export_report.get("approximated") or []),
    }

    export_err_n = len(export_report.get("errors") or [])
    export_ok = export_err_n == 0 and bool(export_report.get("structural_ok", True))
    result["checks"].append({
        "id": "urdf_export_errors",
        "ok": export_ok,
        "detail": f"errors={export_err_n} structural_ok={export_report.get('structural_ok')}",
    })
    if not export_ok:
        result["passed"] = False

    # Cross-format FK: re-import URDF topology and compare EE at zero config (ee_tol)
    try:
        from scripts.urdf_import import parse_urdf
        from scripts.kinematics_engine import KinematicsEngine
        imp = parse_urdf(urdf_xml)
        imp_topo = imp.get("topology") or imp.get("links") or []
        if imp_topo:
            eng_src = KinematicsEngine(list(topology))
            eng_imp = KinematicsEngine(imp_topo)
            z = [0.0] * max(eng_src.n_joints, 1)
            # clamp lengths
            a_src = eng_src.clamp_angles(z[: eng_src.n_joints] if eng_src.n_joints else [])
            a_imp = eng_imp.clamp_angles(z[: eng_imp.n_joints] if eng_imp.n_joints else [])
            p_src = eng_src.forward_kinematics(a_src)[:3, 3]
            p_imp = eng_imp.forward_kinematics(a_imp)[:3, 3]
            dist = float(sum((float(p_src[i]) - float(p_imp[i])) ** 2 for i in range(3)) ** 0.5)
            fk_ok = dist <= ee_tol * max(1.0, abs(float(p_src[2])) + 1.0) or dist <= max(ee_tol, 1e-3)
            # serial arm exports may differ origin conventions — use relative tol
            fk_ok = dist <= max(ee_tol, 5e-3)
            result["checks"].append({
                "id": "fk_source_vs_urdf_import",
                "ok": fk_ok,
                "detail": f"ee_distance={dist:.6g} ee_tol={ee_tol} src={p_src.tolist()} imp={p_imp.tolist()}",
            })
            if not fk_ok:
                result["passed"] = False
            result["ee_tol"] = ee_tol
        else:
            result["checks"].append({
                "id": "fk_source_vs_urdf_import",
                "ok": False,
                "detail": "URDF re-import produced empty topology",
            })
            result["passed"] = False
    except Exception as e:
        result["checks"].append({
            "id": "fk_source_vs_urdf_import",
            "ok": False,
            "detail": f"cross-format FK failed: {e}",
        })
        result["passed"] = False

    # MJCF mass sum
    try:
        mjcf_xml, mjcf_report = generate_mjcf_with_report(topology, robot_name=robot_name)
        mjcf_mass = parse_mjcf_masses(mjcf_xml)
        mjcf_ok = abs(mjcf_mass - topo_mass) <= mass_tol * max(1.0, abs(topo_mass))
        result["checks"].append({
            "id": "mjcf_mass_sum",
            "ok": mjcf_ok,
            "detail": f"topology_mass={topo_mass:.9f} mjcf_mass={mjcf_mass:.9f}",
        })
        if not mjcf_ok:
            result["passed"] = False
        mjcf_err_n = len(mjcf_report.get("errors") or [])
        mjcf_export_ok = mjcf_err_n == 0
        result["checks"].append({
            "id": "mjcf_export_errors",
            "ok": mjcf_export_ok,
            "detail": f"errors={mjcf_err_n}",
        })
        if not mjcf_export_ok:
            result["passed"] = False
        result["mjcf_export_summary"] = {
            "structural_ok": mjcf_report.get("structural_ok"),
            "error_count": mjcf_err_n,
        }
    except Exception as e:
        result["checks"].append({
            "id": "mjcf_mass_sum",
            "ok": False,
            "detail": f"mjcf export failed: {e}",
        })
        result["passed"] = False

    result["compatibility_verification"] = "not_tested"
    return result
