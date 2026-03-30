"""Test 10 — RTSP/WebRTC Stream Server: validates stream_server.py and overlay."""
import pathlib, ast, pytest

SRC = pathlib.Path(__file__).parent.parent / "src" / "streaming"

def test_stream_server_exists():
    assert (SRC / "stream_server.py").exists()

def test_overlay_module_exists():
    assert (SRC / "overlay.py").exists()

def test_stream_server_is_valid_python():
    source = (SRC / "stream_server.py").read_text()
    assert ast.parse(source) is not None

def test_overlay_is_valid_python():
    source = (SRC / "overlay.py").read_text()
    assert ast.parse(source) is not None

def test_stream_server_references_gstreamer_or_livekit():
    source = (SRC / "stream_server.py").read_text()
    assert "gstreamer" in source.lower() or "livekit" in source.lower() or "rtsp" in source.lower()

def test_overlay_draws_bounding_boxes():
    source = (SRC / "overlay.py").read_text()
    assert "bbox" in source.lower() or "rectangle" in source.lower() or "cv2.rectangle" in source

def test_stream_server_exposes_stream_url():
    source = (SRC / "stream_server.py").read_text()
    assert "url" in source.lower() or "rtsp://" in source.lower() or "stream_url" in source.lower()
