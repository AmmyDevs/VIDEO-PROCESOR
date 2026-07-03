import cv2
import numpy as np
from ultralytics import YOLO

_model = None


def load_model():
    global _model
    if _model is None:
        _model = YOLO("yolov8n.pt")
    return _model


def detect(frame, conf=0.4, track=False, imgsz=416):
    model = load_model()

    if track:
        results = model.track(
            frame,
            conf=conf,
            verbose=False,
            persist=True,
            tracker="bytetrack.yaml",
            imgsz=imgsz,
        )
    else:
        results = model(frame, conf=conf, verbose=False, imgsz=imgsz)

    detections = []
    for r in results:
        if r.boxes is None:
            continue
        for box in r.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            cls = int(box.cls[0])
            confidence = float(box.conf[0])
            label = model.names[cls]
            det = {
                "bbox": (x1, y1, x2, y2),
                "label": label,
                "confidence": confidence,
            }
            if track and box.id is not None:
                det["track_id"] = int(box.id[0])
            detections.append(det)

    return detections
