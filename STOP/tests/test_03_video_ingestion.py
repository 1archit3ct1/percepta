"""Test 03 — Video Ingestion: validates ingest.py structure and config."""
import pathlib, ast, pytest

SRC = pathlib.Path(__file__).parent.parent / "src" / "ingestion"

def test_ingest_module_exists():
    assert (SRC / "ingest.py").exists()

def test_config_module_exists():
    assert (SRC / "config.py").exists()

def test_ingest_is_valid_python():
    source = (SRC / "ingest.py").read_text()
    tree = ast.parse(source)  # raises SyntaxError if invalid
    assert tree is not None

def test_ingest_defines_ingestion_class_or_function():
    source = (SRC / "ingest.py").read_text()
    assert "def " in source or "class " in source

def test_config_defines_stream_url():
    source = (SRC / "config.py").read_text()
    assert "STREAM_URL" in source or "stream_url" in source or "rtsp" in source.lower()

def test_config_defines_fps():
    source = (SRC / "config.py").read_text()
    assert "FPS" in source or "fps" in source

def test_ingest_references_kafka():
    source = (SRC / "ingest.py").read_text()
    assert "kafka" in source.lower() or "producer" in source.lower()

def test_ingest_references_gstreamer_or_cv2():
    source = (SRC / "ingest.py").read_text()
    assert "gstreamer" in source.lower() or "cv2" in source.lower() or "gi.repository" in source.lower()
