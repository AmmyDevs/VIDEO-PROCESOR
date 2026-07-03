import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import cv2
import numpy as np
import pytest
from detector import load_model, detect_and_track


@pytest.fixture(scope="module")
def model():
    return load_model()


@pytest.fixture
def sample_frame():
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    cv2.rectangle(img, (200, 150), (400, 350), (255, 255, 255), -1)
    return img


@pytest.fixture
def car_frame():
    video_path = os.path.join(os.path.dirname(__file__), "..", "..", "sample_videos", "car.mp4")
    cap = cv2.VideoCapture(video_path)
    ret, frame = cap.read()
    cap.release()
    if not ret:
        pytest.skip("Cannot read car.mp4 sample video")
    return frame


def test_model_loads(model):
    assert model is not None


def test_detect_returns_results(model, car_frame):
    results = detect_and_track(car_frame, conf=0.4)
    assert isinstance(results, list)


def test_detection_structure(model, car_frame):
    results = detect_and_track(car_frame, conf=0.4)
    if len(results) == 0:
        pytest.skip("No detections in car frame — try lowering confidence")
    det = results[0]
    assert "bbox" in det
    assert "label" in det
    assert "confidence" in det
    assert "track_id" in det
    assert isinstance(det["bbox"], tuple)
    assert len(det["bbox"]) == 4
    assert isinstance(det["label"], str)
    assert isinstance(det["confidence"], float)
    assert det["track_id"] is not None


def test_detect_car_video(model, car_frame):
    results = detect_and_track(car_frame, conf=0.3)
    assert len(results) >= 1, "Expected at least 1 detection in car video frame"


def test_detect_empty_frame(model):
    black = np.zeros((416, 416, 3), dtype=np.uint8)
    results = detect_and_track(black, conf=0.5)
    assert results == [], "Black frame should return no detections"


def test_confidence_threshold(model, car_frame):
    results_high = detect_and_track(car_frame, conf=0.99)
    results_low = detect_and_track(car_frame, conf=0.1)
    assert len(results_high) <= len(results_low)
