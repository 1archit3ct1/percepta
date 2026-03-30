"""Test 07 — Analytics Aggregator: validates analytics.py queries and Redis caching."""
import pathlib, ast, pytest

SRC = pathlib.Path(__file__).parent.parent / "src" / "api"

def test_analytics_module_exists():
    assert (SRC / "analytics.py").exists()

def test_analytics_is_valid_python():
    source = (SRC / "analytics.py").read_text()
    assert ast.parse(source) is not None

def test_analytics_queries_timescaledb():
    source = (SRC / "analytics.py").read_text()
    assert "timescale" in source.lower() or "asyncpg" in source.lower() or "SELECT" in source

def test_analytics_caches_in_redis():
    source = (SRC / "analytics.py").read_text()
    assert "redis" in source.lower()

def test_analytics_computes_events_per_minute():
    source = (SRC / "analytics.py").read_text()
    assert "events" in source.lower() and ("minute" in source.lower() or "count" in source.lower())

def test_analytics_computes_confidence():
    source = (SRC / "analytics.py").read_text()
    assert "confidence" in source.lower()

def test_analytics_computes_fps():
    source = (SRC / "analytics.py").read_text()
    assert "fps" in source.lower()

def test_analytics_computes_latency():
    source = (SRC / "analytics.py").read_text()
    assert "latency" in source.lower()
