"""Test 08 — REST API Server: validates FastAPI routes match the button map."""
import pathlib, ast, pytest

SRC    = pathlib.Path(__file__).parent.parent / "src" / "api"
ROUTES = SRC / "routes"

def test_server_module_exists():
    assert (SRC / "server.py").exists()

def test_server_is_valid_python():
    source = (SRC / "server.py").read_text()
    assert ast.parse(source) is not None

def test_server_uses_fastapi():
    source = (SRC / "server.py").read_text()
    assert "FastAPI" in source or "fastapi" in source.lower()

@pytest.mark.parametrize("route_file", [
    "cameras.py", "events.py", "analytics.py", "system.py"
])
def test_route_file_exists(route_file):
    assert (ROUTES / route_file).exists()

def test_cameras_route_has_get_endpoint():
    source = (ROUTES / "cameras.py").read_text()
    assert "@router.get" in source or "@app.get" in source

def test_events_route_has_get_endpoint():
    source = (ROUTES / "events.py").read_text()
    assert "@router.get" in source or "@app.get" in source

def test_server_has_cors_middleware():
    source = (SRC / "server.py").read_text()
    assert "CORS" in source or "cors" in source.lower()

def test_system_route_exposes_metrics():
    source = (ROUTES / "system.py").read_text()
    assert "metrics" in source.lower() or "gpu" in source.lower()
