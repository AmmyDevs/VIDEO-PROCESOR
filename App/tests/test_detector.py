import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import cv2
import numpy as np
import pytest
from detector import load_model, detect


@pytest.fixture(scope="module")
def model():
    return load_model()


@pytest.fixture
def car_frame():
    video_path = os.path.join(os.path.dirname(__file__), "..", "sample_videos", "car.mp4")
    cap = cv2.VideoCapture(video_path)
    ret, frame = cap.read()
    cap.release()
    if not ret:
        pytest.skip("Cannot read car.mp4")
    return frame


def test_model_loads(model):
    assert model is not None


def test_detect_returns_list(model, car_frame):
    results = detect(car_frame, conf=0.4)
    assert isinstance(results, list)


def test_detection_structure(model, car_frame):
    results = detect(car_frame, conf=0.4)
    if not results:
        pytest.skip("No detections")
    det = results[0]
    assert "bbox" in det
    assert "label" in det
    assert "confidence" in det
    assert isinstance(det["bbox"], tuple)
    assert len(det["bbox"]) == 4
    assert isinstance(det["label"], str)
    assert isinstance(det["confidence"], float)


def test_detect_car(model, car_frame):
    results = detect(car_frame, conf=0.3)
    assert len(results) >= 1, "Expected at least 1 detection in car frame"


def test_empty_frame(model):
    black = np.zeros((416, 416, 3), dtype=np.uint8)
    results = detect(black, conf=0.5)
    assert results == []


def test_confidence_threshold(model, car_frame):
    high = detect(car_frame, conf=0.99)
    low = detect(car_frame, conf=0.1)
    assert len(high) <= len(low)
