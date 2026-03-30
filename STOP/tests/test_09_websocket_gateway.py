"""Test 09 — WebSocket Gateway: validates ws_gateway.py structure."""
import pathlib, ast, pytest

SRC = pathlib.Path(__file__).parent.parent / "src" / "api"

def test_ws_gateway_exists():
    assert (SRC / "ws_gateway.py").exists()

def test_ws_gateway_is_valid_python():
    source = (SRC / "ws_gateway.py").read_text()
    assert ast.parse(source) is not None

def test_ws_gateway_uses_websocket():
    source = (SRC / "ws_gateway.py").read_text()
    assert "WebSocket" in source or "websocket" in source.lower()

def test_ws_gateway_consumes_kafka():
    source = (SRC / "ws_gateway.py").read_text()
    assert "kafka" in source.lower() or "consumer" in source.lower()

def test_ws_gateway_handles_disconnect():
    source = (SRC / "ws_gateway.py").read_text()
    assert "disconnect" in source.lower() or "WebSocketDisconnect" in source

def test_ws_gateway_route_is_live_events():
    source = (SRC / "ws_gateway.py").read_text()
    assert "/ws/events/live" in source or "events/live" in source
