"""
Export evidence reports — what was preserved, approximated, or dropped.
"""
from __future__ import annotations

from typing import Any, Dict, Tuple
import json
from pathlib import Path

from scripts.canonical_model import SCHEMA_VERSION


def finalize_report(report: Dict[str, Any]) -> Dict[str, Any]:
    for key in ("preserved", "approximated", "defaulted", "unsupported", "warnings", "errors"):
        report.setdefault(key, [])
    report.setdefault("schema_version", SCHEMA_VERSION)
    report.setdefault("compatibility_verification", "not_tested")
    return report


def report_to_markdown(report: Dict[str, Any]) -> str:
    r = finalize_report(dict(report))
    lines = [
        f"# VortexA export report — {r.get('robot_name', 'robot')}",
        "",
        f"- **Format:** {r.get('target_format')}",
        f"- **Exporter:** {r.get('exporter', {}).get('id')} v{r.get('exporter', {}).get('version')}",
        f"- **Canonical schema:** {r.get('schema_version')}",
        f"- **Structural OK:** {r.get('structural_ok')}",
        f"- **Compatibility verification:** {r.get('compatibility_verification')}",
        "",
        "## Preserved",
    ]
    lines += [f"- {x}" for x in (r.get("preserved") or ["_(none listed)_"])]
    lines += ["", "## Approximated"]
    lines += [f"- {x}" for x in (r.get("approximated") or ["_(none)_"])]
    lines += ["", "## Defaulted"]
    lines += [f"- {x}" for x in (r.get("defaulted") or ["_(none)_"])]
    lines += ["", "## Unsupported / dropped"]
    lines += [f"- {x}" for x in (r.get("unsupported") or ["_(none)_"])]
    if r.get("errors"):
        lines += ["", "## Errors"]
        lines += [f"- {x}" for x in r["errors"]]
    if r.get("warnings"):
        lines += ["", "## Warnings"]
        lines += [f"- {x}" for x in r["warnings"]]
    lines += [
        "",
        "---",
        "_This report does not certify simulator behaviour or safety._",
        "",
    ]
    return "\n".join(lines)


def write_report_pair(out_dir: Path, report: Dict[str, Any], stem: str = "export_report") -> Tuple[Path, Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    r = finalize_report(dict(report))
    jp = out_dir / f"{stem}.json"
    mp = out_dir / f"{stem}.md"
    jp.write_text(json.dumps(r, indent=2), encoding="utf-8")
    mp.write_text(report_to_markdown(r), encoding="utf-8")
    return jp, mp
