import cv2
import numpy as np
from ultralytics import YOLO

_model = None

def load_model():
    global _model
    if _model is None:
        _model = YOLO("yolov8n.pt")
    return _model

def detect(frame, conf=0.4):
    model = load_model()
    results = model(frame, conf=conf, verbose=False)
    detections = []
    for r in results:
        for box in r.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            cls = int(box.cls[0])
            confidence = float(box.conf[0])
            label = model.names[cls]
            detections.append({
                "bbox": (x1, y1, x2, y2),
                "label": label,
                "confidence": confidence,
            })
    return detections
