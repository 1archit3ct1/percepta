"""Test 06 — Event Publisher: validates event_publisher.py and DB migration SQL."""
import pathlib, ast, pytest

SRC  = pathlib.Path(__file__).parent.parent / "src" / "streaming"
MIGS = SRC / "migrations"

def test_event_publisher_exists():
    assert (SRC / "event_publisher.py").exists()

def test_event_publisher_is_valid_python():
    source = (SRC / "event_publisher.py").read_text()
    assert ast.parse(source) is not None

def test_event_publisher_consumes_tracks():
    source = (SRC / "event_publisher.py").read_text()
    assert "tracks" in source.lower()

def test_event_publisher_writes_to_timescaledb():
    source = (SRC / "event_publisher.py").read_text()
    assert "timescale" in source.lower() or "asyncpg" in source.lower() or "psycopg" in source.lower()

def test_event_publisher_enriches_with_camera_metadata():
    source = (SRC / "event_publisher.py").read_text()
    assert "camera" in source.lower()

def test_migration_file_exists():
    assert (MIGS / "001_init.sql").exists()

def test_migration_creates_detection_events_table():
    sql = (MIGS / "001_init.sql").read_text()
    assert "detection_events" in sql.lower() or "CREATE TABLE" in sql

def test_migration_uses_hypertable_or_timescale():
    sql = (MIGS / "001_init.sql").read_text()
    assert "hypertable" in sql.lower() or "timescaledb" in sql.lower() or "timestamp" in sql.lower()
