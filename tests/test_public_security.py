"""Public-mode policy, rate limiter fail-closed, origin gate."""
from scripts.security import (
    RateLimiter,
    origin_allowed,
    public_action_blocked,
)


def test_public_blocks_sensitive_actions():
    for a in ("save_project", "release_pack", "export_usd", "bom", "assign_material"):
        assert public_action_blocked(a)
    assert not public_action_blocked("health")
    assert not public_action_blocked("compute_fk")
    assert not public_action_blocked("load_template")


def test_origin_public_requires_allowlist():
    allowed = {"http://127.0.0.1:8080", "http://localhost:8080"}
    assert origin_allowed("http://127.0.0.1:8080", allowed, public_mode=True)
    assert not origin_allowed(None, allowed, public_mode=True)
    assert not origin_allowed("https://evil.example", allowed, public_mode=True)


def test_origin_local_allows_missing():
    allowed = {"http://127.0.0.1:8080"}
    assert origin_allowed(None, allowed, public_mode=False)


def test_rate_limiter_fail_closed_unhashable():
    lim = RateLimiter(rate_per_sec=100, burst=5)

    class _Client:
        pass

    assert lim.allow(_Client()) is True
    assert lim.allow([]) is False  # cannot weak-ref → deny


def test_rate_limiter_burst():
    lim = RateLimiter(rate_per_sec=0.01, burst=3)

    class _Client:
        pass

    k = _Client()
    assert lim.allow(k) and lim.allow(k) and lim.allow(k)
    assert lim.allow(k) is False
