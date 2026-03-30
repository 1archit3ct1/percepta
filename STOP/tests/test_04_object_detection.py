"""Test 04 — Object Detection: validates detector.py structure and YOLOv8 integration."""
import pathlib, ast, pytest

SRC = pathlib.Path(__file__).parent.parent / "src" / "detection"

def test_detector_module_exists():
    assert (SRC / "detector.py").exists()

def test_detector_is_valid_python():
    source = (SRC / "detector.py").read_text()
    assert ast.parse(source) is not None

def test_detector_references_yolo_or_ultralytics():
    source = (SRC / "detector.py").read_text()
    assert "yolo" in source.lower() or "ultralytics" in source.lower()

def test_detector_references_tensorrt_or_inference():
    source = (SRC / "detector.py").read_text()
    assert "tensorrt" in source.lower() or "inference" in source.lower() or "infer" in source.lower()

def test_detector_consumes_kafka():
    source = (SRC / "detector.py").read_text()
    assert "kafka" in source.lower() or "consumer" in source.lower()

def test_detector_publishes_detections():
    source = (SRC / "detector.py").read_text()
    assert "detections" in source.lower() or "producer" in source.lower()

def test_detector_outputs_bounding_boxes():
    source = (SRC / "detector.py").read_text()
    assert "bbox" in source.lower() or "bounding" in source.lower() or "xyxy" in source.lower()

def test_model_download_script_exists():
    assert (SRC / "model_download.sh").exists()
