# bytetrack.py — Simplified ByteTrack multi-object tracking algorithm
import numpy as np

class ByteTracker:
    """Minimal ByteTrack implementation for track ID assignment."""
    def __init__(self, track_thresh=0.5, match_thresh=0.8):
        self.track_thresh = track_thresh
        self.match_thresh = match_thresh
        self._next_id = 1
        self._tracks  = {}  # track_id -> last_bbox

    def update(self, detections):
        """Update tracks with new detections. Returns list of (track_id, bbox, class, conf)."""
        results = []
        for det in detections:
            if det["confidence"] < self.track_thresh:
                continue
            track_id = self._assign_id(det["bbox"])
            results.append({**det, "track_id": track_id})
        return results

    def _assign_id(self, bbox):
        best_id, best_iou = None, 0.0
        for tid, tbbox in self._tracks.items():
            iou = self._iou(bbox, tbbox)
            if iou > best_iou and iou > self.match_thresh:
                best_iou, best_id = iou, tid
        if best_id is None:
            best_id = self._next_id
            self._next_id += 1
        self._tracks[best_id] = bbox
        return best_id

    @staticmethod
    def _iou(a, b):
        ax1, ay1, ax2, ay2 = a
        bx1, by1, bx2, by2 = b
        ix = max(0, min(ax2, bx2) - max(ax1, bx1))
        iy = max(0, min(ay2, by2) - max(ay1, by1))
        inter = ix * iy
        union = (ax2-ax1)*(ay2-ay1) + (bx2-bx1)*(by2-by1) - inter
        return inter / union if union > 0 else 0.0
