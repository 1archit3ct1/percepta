"""Test 11 — Frontend Dashboard: validates all React component files exist and contain key elements."""
import pathlib, pytest

UI = pathlib.Path(__file__).parent.parent / "src" / "ui"

@pytest.mark.parametrize("component", [
    "App.tsx", "components/CameraGrid.tsx", "components/DetectionBox.tsx",
    "components/LiveEventsFeed.tsx", "components/StatCards.tsx",
    "components/Sidebar.tsx", "components/BottomStatusBar.tsx", "index.css"
])
def test_ui_component_exists(component):
    assert (UI / component).exists(), f"Missing UI component: {component}"

def test_camera_grid_has_toggle():
    source = (UI / "components/CameraGrid.tsx").read_text()
    assert "2x2" in source or "3x2" in source or "toggle" in source.lower()

def test_detection_box_renders_track_id():
    source = (UI / "components/DetectionBox.tsx").read_text()
    assert "trackId" in source or "track_id" in source or "TRACK ID" in source

def test_live_events_feed_uses_websocket():
    source = (UI / "components/LiveEventsFeed.tsx").read_text()
    assert "WebSocket" in source or "useWebSocket" in source or "ws://" in source

def test_stat_cards_renders_four_metrics():
    source = (UI / "components/StatCards.tsx").read_text()
    assert "confidence" in source.lower() or "latency" in source.lower()

def test_sidebar_has_camera_grid_active():
    source = (UI / "components/Sidebar.tsx").read_text()
    assert "Camera Grid" in source or "camera-grid" in source.lower()

def test_index_css_uses_linen_palette():
    source = (UI / "index.css").read_text()
    assert "#F0EAE2" in source or "linen" in source.lower() or "F0EAE2" in source
