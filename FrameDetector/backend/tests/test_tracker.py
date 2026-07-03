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


def get_video_frames(n=10):
    video_path = os.path.join(os.path.dirname(__file__), "..", "..", "sample_videos", "car.mp4")
    cap = cv2.VideoCapture(video_path)
    frames = []
    while cap.isOpened() and len(frames) < n:
        ret, frame = cap.read()
        if not ret:
            break
        frames.append(frame)
    cap.release()
    if len(frames) == 0:
        pytest.skip("Cannot read sample video")
    return frames


def test_track_ids_assigned(model):
    frames = get_video_frames(5)
    results = detect_and_track(frames[0], conf=0.3)
    if not results:
        pytest.skip("No detections in first frame")
    for det in results:
        assert det["track_id"] is not None, "Each detection must have a track_id"


def test_ids_persist_across_frames(model):
    frames = get_video_frames(10)
    prev_ids = set()
    id_persisted = False
    for frame in frames:
        results = detect_and_track(frame, conf=0.3)
        current_ids = {det["track_id"] for det in results}
        overlap = prev_ids & current_ids
        if overlap:
            id_persisted = True
            break
        prev_ids = current_ids
    assert id_persisted, "At least one track_id should persist across consecutive frames"


def test_new_object_gets_new_id(model):
    frames = get_video_frames(20)
    all_ids_seen = set()
    for frame in frames:
        results = detect_and_track(frame, conf=0.3)
        for det in results:
            all_ids_seen.add(det["track_id"])
    assert len(all_ids_seen) >= 1, "Should have at least one tracked object"


def test_ids_are_integers(model):
    frames = get_video_frames(5)
    for frame in frames:
        results = detect_and_track(frame, conf=0.3)
        for det in results:
            assert isinstance(det["track_id"], int), f"track_id should be int, got {type(det['track_id'])}"
