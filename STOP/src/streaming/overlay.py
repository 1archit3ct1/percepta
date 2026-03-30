# overlay.py — Bounding box overlay renderer
import cv2
import numpy as np

ACCENT = (90, 122, 196)  # BGR terracotta

def draw_detections(frame: np.ndarray, tracks: list) -> np.ndarray:
    """Draw bounding boxes and track labels onto a frame."""
    out = frame.copy()
    for t in tracks:
        bbox = t.get("bbox", [])
        if len(bbox) < 4:
            continue
        x1, y1, x2, y2 = [int(v) for v in bbox]
        label = f"TRACK ID: {t['track_id']} - {t['class'].upper()}"
        cv2.rectangle(out, (x1, y1), (x2, y2), ACCENT, 2)
        cv2.rectangle(out, (x1, y1-20), (x1+len(label)*7, y1), ACCENT, -1)
        cv2.putText(out, label, (x1+2, y1-5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255,255,255), 1)
    return out
