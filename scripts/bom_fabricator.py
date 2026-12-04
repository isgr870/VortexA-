"""
Bill of materials + fabrication brief from VortexA topology.

Design-time guidance only — not certified engineering or a supplier quote.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

ROOT = Path(__file__).resolve().parents[1]
MATERIALS_PATH = ROOT / "assets" / "kit" / "materials_physical.json"

# Map legacy material names → physical catalog ids
_LEGACY = {
    "aluminum": "aluminum_6061",
    "carbon": "carbon_fiber_laminate",
    "titanium": "titanium_grade5",
    "plastic": "abs",
    "steel": "steel_mild",
    "abs": "abs",
}


def load_materials_catalog() -> Dict[str, Any]:
    if MATERIALS_PATH.is_file():
        return json.loads(MATERIALS_PATH.read_text(encoding="utf-8"))
    return {"materials": [], "actuator_hints": [], "fastener_hints": [], "disclaimer": ""}


def _mat_index(catalog: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {m["id"]: m for m in catalog.get("materials") or [] if m.get("id")}


def resolve_material_id(raw: Optional[str]) -> str:
    if not raw:
        return "aluminum_6061"
    key = str(raw).strip().lower().replace(" ", "_").replace("-", "_")
    if key in _LEGACY:
        return _LEGACY[key]
    return key


def _cylinder_volume_m3(length_m: float, radius_m: float) -> float:
    return math.pi * radius_m * radius_m * max(length_m, 0.0)


def suggest_stock(length_m: float, radius_m: float, forms: List[str]) -> str:
    """Human stock suggestion from approximate cylinder envelope."""
    od_mm = max(radius_m * 2 * 1000, 5.0)
    len_mm = max(length_m * 1000, 10.0)
    # add small machining allowance
    od_s = int(math.ceil(od_mm / 5.0) * 5)
    len_s = int(math.ceil(len_mm / 10.0) * 10) + 10
    if "tube" in forms:
        return f"Tube ~Ø{od_s} mm × {len_s} mm (cut allowance included)"
    if "plate" in forms:
        return f"Plate/bar envelope ~{od_s}×{od_s}×{len_s} mm"
    if "filament" in forms:
        return f"Print volume ~Ø{od_s}×{len_s} mm — orient for strength"
    return f"Stock envelope ~Ø{od_s} mm × {len_s} mm"


def actuator_hint_for_joint(link: Dict[str, Any], catalog: Dict[str, Any]) -> Optional[str]:
    jtype = str(link.get("type") or "fixed")
    if jtype == "fixed":
        return None
    lim = link.get("limit") or {}
    try:
        effort = float(lim.get("effort", 50))
    except (TypeError, ValueError):
        effort = 50.0
    hints = catalog.get("actuator_hints") or []
    # effort in model is often N or N·m loosely — treat as relative scale
    if effort < 5:
        pick = "servo_hobby"
    elif effort < 25:
        pick = "servo_bus"
    elif jtype == "prismatic":
        pick = "stepper_nema17"
    else:
        pick = "bldc_planetary"
    for h in hints:
        if h.get("id") == pick:
            return f"{h.get('label')} (hint torque {h.get('torque_nm_hint')} N·m — size properly)"
    return pick


def build_bom(
    topology: Sequence[Dict[str, Any]],
    *,
    robot_name: str = "vortexa_robot",
) -> Dict[str, Any]:
    catalog = load_materials_catalog()
    by_id = _mat_index(catalog)
    items: List[Dict[str, Any]] = []
    total_mass = 0.0
    material_mass: Dict[str, float] = {}
    joint_count = 0
    warnings: List[str] = []

    for i, link in enumerate(topology):
        name = str(link.get("name") or f"link_{i}")
        mid = resolve_material_id(link.get("material"))
        meta = by_id.get(mid)
        if meta is None:
            warnings.append(f"{name}: material '{mid}' not in physical catalog — using aluminum_6061")
            mid = "aluminum_6061"
            meta = by_id.get(mid) or {
                "name": mid,
                "density_kg_m3": 2700,
                "forms": ["tube"],
                "fabrication": [],
                "typical_use": "",
            }

        try:
            length = float(link.get("length") or 0.2)
            radius = float(link.get("radius") or 0.05)
        except (TypeError, ValueError):
            length, radius = 0.2, 0.05

        # Prefer explicit mass; else density × cylinder volume
        mass_src = "input"
        try:
            mass = float(link.get("mass"))
            if not math.isfinite(mass) or mass < 0:
                raise ValueError
        except (TypeError, ValueError):
            dens = float(meta.get("density_kg_m3") or 2700)
            mass = dens * _cylinder_volume_m3(length, radius)
            mass_src = "estimated_from_density_x_cylinder"

        total_mass += mass
        material_mass[mid] = material_mass.get(mid, 0.0) + mass

        jtype = str(link.get("type") or "fixed")
        if jtype != "fixed":
            joint_count += 1

        forms = list(meta.get("forms") or ["bar"])
        items.append({
            "part": name,
            "role": jtype,
            "material_id": mid,
            "material_name": meta.get("name") or mid,
            "mass_kg": round(mass, 4),
            "mass_source": mass_src,
            "length_m": round(length, 4),
            "radius_m": round(radius, 4),
            "stock_suggestion": suggest_stock(length, radius, forms),
            "fabrication": list(meta.get("fabrication") or []),
            "actuator_hint": actuator_hint_for_joint(link, catalog),
            "typical_use": meta.get("typical_use") or "",
        })

    # Aggregate buy list by material
    buy: List[Dict[str, Any]] = []
    for mid, mkg in sorted(material_mass.items(), key=lambda x: -x[1]):
        meta = by_id.get(mid) or {}
        buy.append({
            "material_id": mid,
            "material_name": meta.get("name") or mid,
            "total_mass_kg": round(mkg, 4),
            "forms": meta.get("forms") or [],
            "notes": meta.get("notes") or "",
        })

    hardware = []
    if joint_count:
        hardware.append({
            "item": "Deep-groove ball bearings (pair per revolute joint)",
            "qty_hint": joint_count * 2,
            "note": "Size to shaft; verify radial/axial load — placeholder count only",
        })
        hardware.append({
            "item": "Shaft / shoulder screws for joint axes",
            "qty_hint": joint_count,
            "note": "Match bearing ID and link design",
        })
        hardware.append({
            "item": "M5–M6 socket head screws + locknuts (structural)",
            "qty_hint": max(joint_count * 8, 16),
            "note": "Budget fasteners; refine in detailed design",
        })
        hardware.append({
            "item": "Cable carriers / wire harness allowance",
            "qty_hint": 1,
            "note": "Not modeled in topology — plan early for moving joints",
        })
        hardware.append({
            "item": "Motor controllers / PSU (system level)",
            "qty_hint": 1,
            "note": "Outside link BOM — size to actuator set",
        })

    return {
        "vortexa_bom": "1.1",
        "version": "3.9.3",
        "robot_name": robot_name,
        "materials_provenance": catalog.get("provenance"),
        "materials_units": catalog.get("units"),
        "disclaimer": catalog.get("disclaimer")
        or "Estimates only — verify with datasheets before physical build.",
        "part_count": len(items),
        "joint_count": joint_count,
        "total_mass_kg": round(total_mass, 4),
        "items": items,
        "materials_buy_list": buy,
        "hardware_estimates": hardware,
        "fastener_hints": list(catalog.get("fastener_hints") or []),
        "warnings": warnings,
        "know_before_you_build": [
            "Every moving joint needs an actuator sized for real torque, not only the model effort field.",
            "Cylinder geometry is a stand-in — real links may be tubes, boxes, or machined pockets.",
            "Hardware_estimates are count heuristics — not a purchasing spec.",
            "Validate reach, payload, and tipping on the real mass budget before cutting metal.",
        ],
    }


def fabrication_brief(
    topology: Sequence[Dict[str, Any]],
    *,
    robot_name: str = "vortexa_robot",
) -> Dict[str, Any]:
    bom = build_bom(topology, robot_name=robot_name)
    catalog = load_materials_catalog()
    processes = set()
    for it in bom["items"]:
        for p in it.get("fabrication") or []:
            processes.add(p)
    actuators = [it["actuator_hint"] for it in bom["items"] if it.get("actuator_hint")]
    return {
        "vortexa_fabrication_brief": "1.0",
        "version": "3.9.0",
        "robot_name": robot_name,
        "summary": {
            "parts": bom["part_count"],
            "actuated_joints": bom["joint_count"],
            "estimated_structure_mass_kg": bom["total_mass_kg"],
            "distinct_materials": len(bom["materials_buy_list"]),
        },
        "process_set": sorted(processes),
        "actuator_hints": actuators,
        "materials_buy_list": bom["materials_buy_list"],
        "fastener_hints": bom["fastener_hints"],
        "know_before_you_build": bom["know_before_you_build"],
        "bom": bom,
        "disclaimer": bom["disclaimer"],
        "next_creative_steps": [
            "Assign real materials per link in the model (not only aluminum default).",
            "Replace cylinder proxies with your CAD envelope when ready; keep mass honest.",
            "Export URDF/MJCF with evidence report after material pass.",
            "Run equivalence before treating the description as release-ready.",
        ],
    }


def bom_markdown(bom: Dict[str, Any]) -> str:
    lines = [
        f"# BOM — {bom.get('robot_name', 'robot')}",
        "",
        f"**Estimated structure mass:** {bom.get('total_mass_kg')} kg  ",
        f"**Parts / joints:** {bom.get('part_count')} / {bom.get('joint_count')}",
        "",
        f"_{bom.get('disclaimer')}_",
        "",
        "## Parts",
        "",
        "| Part | Role | Material | Mass (kg) | Stock suggestion |",
        "|------|------|----------|-----------|------------------|",
    ]
    for it in bom.get("items") or []:
        lines.append(
            f"| {it['part']} | {it['role']} | {it['material_name']} | "
            f"{it['mass_kg']} | {it['stock_suggestion']} |"
        )
    lines += ["", "## Materials to source", ""]
    for b in bom.get("materials_buy_list") or []:
        lines.append(
            f"- **{b['material_name']}** (~{b['total_mass_kg']} kg) — forms: "
            f"{', '.join(b.get('forms') or [])}"
        )
    if bom.get("hardware_estimates"):
        lines += ["", "## Hardware estimates (heuristic)", ""]
        for h in bom["hardware_estimates"]:
            lines.append(f"- **{h.get('item')}** × {h.get('qty_hint')} — {h.get('note','')}")
    lines += ["", "## Know before you build", ""]
    for k in bom.get("know_before_you_build") or []:
        lines.append(f"- {k}")
    lines.append("")
    return "\n".join(lines)
