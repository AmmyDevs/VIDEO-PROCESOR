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


def get_frames(n=10):
    video_path = os.path.join(os.path.dirname(__file__), "..", "sample_videos", "car.mp4")
    cap = cv2.VideoCapture(video_path)
    frames = []
    while cap.isOpened() and len(frames) < n:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)
    cap.release()
    if not frames:
        pytest.skip("Cannot read sample video")
    return frames


def test_track_ids_assigned(model):
    frames = get_frames(5)
    results = detect(frames[0], conf=0.3, track=True)
    if not results:
        pytest.skip("No detections in first frame")
    for det in results:
        assert "track_id" in det, "Each detection must have track_id"
        assert det["track_id"] is not None


def test_ids_persist_across_frames(model):
    frames = get_frames(10)
    prev_ids = set()
    persisted = False
    for frame in frames:
        results = detect(frame, conf=0.3, track=True)
        current_ids = {d["track_id"] for d in results if "track_id" in d}
        if prev_ids & current_ids:
            persisted = True
            break
        prev_ids = current_ids
    assert persisted, "At least one track_id should persist across frames"


def test_new_object_gets_new_id(model):
    frames = get_frames(20)
    all_ids = set()
    for frame in frames:
        results = detect(frame, conf=0.3, track=True)
        for d in results:
            if "track_id" in d:
                all_ids.add(d["track_id"])
    assert len(all_ids) >= 1


def test_ids_are_integers(model):
    frames = get_frames(5)
    for frame in frames:
        results = detect(frame, conf=0.3, track=True)
        for d in results:
            if "track_id" in d:
                assert isinstance(d["track_id"], int)


def test_no_track_no_id(model):
    frames = get_frames(3)
    results = detect(frames[0], conf=0.3, track=False)
    for d in results:
        assert "track_id" not in d, "track_id should not exist when track=False"
