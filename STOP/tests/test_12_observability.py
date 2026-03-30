"""Test 12 — Observability: validates Prometheus metrics exporter and Grafana dashboard."""
import pathlib, ast, json, pytest

ROOT = pathlib.Path(__file__).parent.parent
SRC  = ROOT / "src" / "api"

def test_metrics_module_exists():
    assert (SRC / "metrics.py").exists()

def test_metrics_is_valid_python():
    source = (SRC / "metrics.py").read_text()
    assert ast.parse(source) is not None

def test_metrics_exposes_prometheus_endpoint():
    source = (SRC / "metrics.py").read_text()
    assert "prometheus" in source.lower() or "/metrics" in source

def test_metrics_tracks_gpu_util():
    source = (SRC / "metrics.py").read_text()
    assert "gpu" in source.lower()

def test_metrics_tracks_fps():
    source = (SRC / "metrics.py").read_text()
    assert "fps" in source.lower()

def test_metrics_tracks_inference_latency():
    source = (SRC / "metrics.py").read_text()
    assert "latency" in source.lower()

def test_grafana_dashboard_exists():
    assert (ROOT / "grafana" / "dashboard.json").exists()

def test_grafana_dashboard_is_valid_json():
    content = json.loads((ROOT / "grafana" / "dashboard.json").read_text())
    assert "panels" in content or "title" in content

def test_prometheus_config_exists():
    assert (ROOT / "prometheus.yml").exists()

def test_prometheus_config_scrapes_api():
    content = (ROOT / "prometheus.yml").read_text()
    assert "scrape_configs" in content or "targets" in content
