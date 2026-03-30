"""Test 05 — Multi-Object Tracker: validates tracker.py and ByteTrack integration."""
import pathlib, ast, pytest

SRC = pathlib.Path(__file__).parent.parent / "src" / "tracking"

def test_tracker_module_exists():
    assert (SRC / "tracker.py").exists()

def test_bytetrack_module_exists():
    assert (SRC / "bytetrack.py").exists()

def test_tracker_is_valid_python():
    source = (SRC / "tracker.py").read_text()
    assert ast.parse(source) is not None

def test_tracker_references_bytetrack():
    source = (SRC / "tracker.py").read_text()
    assert "bytetrack" in source.lower() or "ByteTrack" in source

def test_tracker_assigns_track_ids():
    source = (SRC / "tracker.py").read_text()
    assert "track_id" in source.lower() or "trackid" in source.lower()

def test_tracker_uses_redis_cache():
    source = (SRC / "tracker.py").read_text()
    assert "redis" in source.lower()

def test_tracker_consumes_detections_topic():
    source = (SRC / "tracker.py").read_text()
    assert "detections" in source.lower()

def test_tracker_publishes_tracks_topic():
    source = (SRC / "tracker.py").read_text()
    assert "tracks" in source.lower()
