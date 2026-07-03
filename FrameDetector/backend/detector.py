import cv2
import numpy as np
from ultralytics import YOLO

_model = None


def load_model():
    global _model
    if _model is None:
        _model = YOLO("yolov8n.pt")
    return _model


_frame_count = 0


def detect_and_track(frame, conf=0.4):
    global _frame_count
    model = load_model()
    _frame_count += 1
    results = model.track(
        frame,
        conf=conf,
        verbose=False,
        persist=True,
        tracker="bytetrack.yaml",
        imgsz=416,
    )
    detections = []
    for r in results:
        if r.boxes is None:
            continue
        for box in r.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            cls = int(box.cls[0])
            confidence = float(box.conf[0])
            label = model.names[cls]
            track_id = int(box.id[0]) if box.id is not None else _frame_count
            detections.append({
                "bbox": (x1, y1, x2, y2),
                "label": label,
                "confidence": confidence,
                "track_id": track_id,
            })
    return detections
