"""Path, name safety, rate limiting, public-mode policy for VortexA bridge."""
from __future__ import annotations

import re
import time
import weakref
from pathlib import Path
from typing import Any, Optional, Set

SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
SAFE_TEMPLATE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")

# Default public demo blocked actions (file / project / full export surface)
DEFAULT_PUBLIC_BLOCKED = frozenset({
    "save_project", "load_project", "list_projects",
    "motion_save", "motion_list", "import_urdf",
    "export_ros2", "export_mjcf", "export_usd", "release_pack",
    "export_trajectory", "export_trajectory_csv",
    "assign_material", "bom", "fabrication_brief",
})


def safe_name(name: str | None, default: str = "vortexa") -> str:
    if not name or not isinstance(name, str):
        return default
    name = name.strip().replace(" ", "_")
    if not SAFE_NAME_RE.match(name):
        cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name)[:64].strip("._-")
        return cleaned or default
    return name


def safe_template_name(name: str | None, default: str = "articulated_arm") -> str:
    if not name or not isinstance(name, str):
        return default
    name = name.strip()
    if not SAFE_TEMPLATE_RE.match(name):
        return default
    return name


def resolve_under(root: Path, *parts: str) -> Path:
    """Resolve path and require it stays under root (no traversal)."""
    root = root.resolve()
    candidate = root.joinpath(*parts).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as e:
        raise PermissionError(f"Path escapes allowed directory: {candidate}") from e
    return candidate


def origin_allowed(origin: Optional[str], allowed: Set[str], *, public_mode: bool) -> bool:
    """Return True if origin may use the bridge."""
    allowed_norm = {o.rstrip("/") for o in allowed if o}
    if public_mode:
        if not origin:
            return False
        return origin.rstrip("/") in allowed_norm
    if not origin:
        return True  # non-browser clients
    if origin.startswith("http://") or origin.startswith("https://"):
        if not allowed_norm:
            return True
        return origin.rstrip("/") in allowed_norm
    return True


class RateLimiter:
    """Token-bucket rate limiter. Fail-closed if connection cannot be tracked."""

    def __init__(self, rate_per_sec: float = 5.0, burst: float = 10.0):
        self.rate = float(rate_per_sec)
        self.burst = float(burst)
        self._buckets: Any = weakref.WeakKeyDictionary()

    def allow(self, key: Any) -> bool:
        now = time.monotonic()
        try:
            tokens, last = self._buckets.get(key, (self.burst, now))
            tokens = min(self.burst, tokens + (now - last) * self.rate)
            ok = tokens >= 1.0
            self._buckets[key] = (tokens - 1.0 if ok else tokens, now)
            return ok
        except TypeError:
            return False  # fail closed


def public_action_blocked(action: Optional[str], blocked: Optional[Set[str]] = None) -> bool:
    b = blocked if blocked is not None else DEFAULT_PUBLIC_BLOCKED
    return (action or "") in b
