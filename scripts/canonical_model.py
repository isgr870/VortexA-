"""
VortexA canonical robot model — validation & normalization (schema 1.0.0).
Foundation for exporters and provenance. See docs/CANONICAL_MODEL.md.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple
import math
import re

SCHEMA_ID = "vortexa.canonical_robot"
SCHEMA_VERSION = "1.0.0"

_JOINT_TYPES = frozenset({"fixed", "revolute", "continuous", "prismatic"})


def _finite(x: Any) -> bool:
    try:
        v = float(x)
        return math.isfinite(v)
    except (TypeError, ValueError):
        return False


def _safe_name(name: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_\-]", "_", (name or "").strip())
    return s[:64] or "link"


def topology_to_issues(topology: Sequence[Dict[str, Any]]) -> List[Dict[str, str]]:
    """Structural checks on legacy topology list (link-embedded joints)."""
    issues: List[Dict[str, str]] = []
    if not topology:
        issues.append({
            "level": "error",
            "code": "empty",
            "message": "No links — model is empty.",
        })
        return issues

    names: List[str] = []
    for i, link in enumerate(topology):
        if not isinstance(link, dict):
            issues.append({
                "level": "error",
                "code": "invalid_link",
                "message": f"Link index {i} is not an object.",
            })
            continue
        name = link.get("name") or f"link_{i}"
        if name in names:
            issues.append({
                "level": "error",
                "code": "dup_name",
                "message": f"Duplicate link name: {name}",
            })
        names.append(name)

        mass = link.get("mass")
        if mass is not None and not _finite(mass):
            issues.append({
                "level": "error",
                "code": "nonfinite_mass",
                "message": f"{name}: mass is not a finite number.",
            })
        elif mass is not None and float(mass) < 0:
            issues.append({
                "level": "error",
                "code": "negative_mass",
                "message": f"{name}: mass must be >= 0.",
            })

        for key in ("length", "radius"):
            if link.get(key) is not None and not _finite(link.get(key)):
                issues.append({
                    "level": "error",
                    "code": "nonfinite_geom",
                    "message": f"{name}: {key} is not finite.",
                })

        jt = link.get("type")
        if jt is not None and str(jt) not in _JOINT_TYPES and str(jt) not in ("base", "world"):
            # base/world often used for root
            if str(jt) not in _JOINT_TYPES:
                issues.append({
                    "level": "warning",
                    "code": "unknown_joint_type",
                    "message": f"{name}: joint type '{jt}' is outside v1 set {_JOINT_TYPES}.",
                })

        lim = link.get("limit")
        if isinstance(lim, dict):
            for lk in ("lower", "upper", "effort", "velocity"):
                if lim.get(lk) is not None and not _finite(lim.get(lk)):
                    issues.append({
                        "level": "error",
                        "code": "nonfinite_limit",
                        "message": f"{name}: limit.{lk} is not finite.",
                    })

        inertia = link.get("inertia")
        if isinstance(inertia, dict):
            for ik in ("ixx", "iyy", "izz", "ixy", "ixz", "iyz"):
                if inertia.get(ik) is not None and not _finite(inertia.get(ik)):
                    issues.append({
                        "level": "error",
                        "code": "nonfinite_inertia",
                        "message": f"{name}: inertia.{ik} is not finite.",
                    })

    # parent references: name or numeric index into topology
    name_set = set(names)
    n = len(topology)
    for i, link in enumerate(topology):
        if not isinstance(link, dict):
            continue
        parent = link.get("parent")
        name = link.get("name") or f"link_{i}"
        if parent is None or parent == "" or parent in ("world", "base"):
            continue
        if isinstance(parent, int) or (isinstance(parent, str) and parent.isdigit()):
            pi = int(parent)
            if pi < 0 or pi >= n or pi == i:
                issues.append({
                    "level": "error",
                    "code": "bad_parent_index",
                    "message": f"{name}: parent index {pi} invalid.",
                })
            continue
        if parent not in name_set:
            issues.append({
                "level": "error",
                "code": "missing_parent",
                "message": f"{name}: parent '{parent}' not found in model.",
            })

    return issues


def validate_canonical_topology(
    topology: Sequence[Dict[str, Any]],
    robot_name: str = "robot",
) -> Dict[str, Any]:
    """
    Return a structural validation report aligned with canonical contract.
    Does not claim simulator compatibility.
    """
    issues = topology_to_issues(topology)
    errors = [x for x in issues if x.get("level") == "error"]
    warnings = [x for x in issues if x.get("level") == "warning"]
    ok = len(errors) == 0 and len(topology) > 0
    return {
        "schema": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "robot_name": robot_name,
        "structural_ok": ok,
        "compatibility_verification": "not_tested",
        "issues": issues,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "part_count": len(topology),
        "note": (
            "Structural/canonical checks only. "
            "Not simulator import verification or safety certification."
        ),
    }


def build_export_skeleton(
    topology: Sequence[Dict[str, Any]],
    *,
    robot_name: str,
    target_format: str,
    exporter_id: str,
    exporter_version: str = "3.7.0",
) -> Dict[str, Any]:
    """Evidence-pack header every emitter should fill and return."""
    v = validate_canonical_topology(topology, robot_name=robot_name)
    return {
        "vortexa_export_report": "1.0",
        "schema": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "robot_name": robot_name,
        "target_format": target_format,
        "exporter": {"id": exporter_id, "version": exporter_version},
        "structural_ok": v["structural_ok"],
        "compatibility_verification": "not_tested",
        "preserved": [],
        "approximated": [],
        "defaulted": [],
        "unsupported": [],
        "warnings": [i["message"] for i in v["issues"] if i.get("level") == "warning"],
        "errors": [i["message"] for i in v["issues"] if i.get("level") == "error"],
    }



def resolve_robot_graph(
    topology: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Normalize a legacy topology list into one graph representation.
    Parent may be name or index; output uses parent_name + parent_index.
    All exporters/validators should prefer this resolved form.
    """
    links: List[Dict[str, Any]] = []
    name_to_idx: Dict[str, int] = {}
    for i, raw in enumerate(topology or []):
        if not isinstance(raw, dict):
            continue
        link = dict(raw)
        name = str(link.get("name") or f"link_{i}")
        link["name"] = name
        link["index"] = i
        name_to_idx[name] = i
        links.append(link)

    edges = []
    for i, link in enumerate(links):
        parent = link.get("parent")
        parent_index = None
        parent_name = None
        if parent is None or parent == "" or parent in ("world", "base"):
            parent_name = "world"
            parent_index = -1
        elif isinstance(parent, int) or (isinstance(parent, str) and str(parent).isdigit()):
            parent_index = int(parent)
            if 0 <= parent_index < len(links):
                parent_name = links[parent_index]["name"]
            else:
                parent_name = f"invalid:{parent_index}"
        else:
            parent_name = str(parent)
            parent_index = name_to_idx.get(parent_name, -1)
        link["parent_name"] = parent_name
        link["parent_index"] = parent_index
        edges.append({"child": link["name"], "parent": parent_name, "joint_type": link.get("type")})

    issues = topology_to_issues(links)
    errors = [x for x in issues if x.get("level") == "error"]
    return {
        "schema": SCHEMA_ID,
        "schema_version": SCHEMA_VERSION,
        "links": links,
        "edges": edges,
        "name_to_index": name_to_idx,
        "structural_ok": len(errors) == 0 and len(links) > 0,
        "issues": issues,
    }
