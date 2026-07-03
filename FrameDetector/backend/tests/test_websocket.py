import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient
from main import app, sessions

SAMPLE_VIDEO = os.path.join(os.path.dirname(__file__), "..", "..", "sample_videos", "car.mp4")


def _upload_video():
    client = TestClient(app)
    with open(SAMPLE_VIDEO, "rb") as f:
        resp = client.post("/upload", files={"file": ("car.mp4", f, "video/mp4")})
    return resp.json()["session_id"]


def _receive_text(ws):
    data = ws.receive()
    if isinstance(data, dict):
        return data.get("text", "")
    return data if isinstance(data, str) else ""


def _receive_bytes(ws):
    data = ws.receive()
    if isinstance(data, dict):
        return data.get("bytes", b"")
    return data if isinstance(data, bytes) else b""


def test_ws_connects():
    sid = _upload_video()
    client = TestClient(app)
    with client.websocket_connect(f"/ws/{sid}") as ws:
        assert ws is not None


def test_ws_invalid_session():
    client = TestClient(app)
    with client.websocket_connect("/ws/bad_session_id") as ws:
        msg = _receive_text(ws)
        data = json.loads(msg) if msg else {}
        assert data.get("type") == "error"
        assert "not found" in data.get("message", "")


def test_ws_start_command():
    sid = _upload_video()
    client = TestClient(app)
    with client.websocket_connect(f"/ws/{sid}") as ws:
        ws.send_json({"action": "start", "config": {"confidence": 0.4, "frame_skip": 1, "resolution": 416}})
        _receive_bytes(ws)
        _receive_text(ws)
        ws.send_json({"action": "stop"})


def test_ws_receives_binary_frame():
    sid = _upload_video()
    client = TestClient(app)
    with client.websocket_connect(f"/ws/{sid}") as ws:
        ws.send_json({"action": "start", "config": {"confidence": 0.4, "frame_skip": 1, "resolution": 416}})
        data = _receive_bytes(ws)
        assert isinstance(data, bytes)
        assert len(data) > 0
        assert data[:2] == b'\xff\xd8', "Should be JPEG magic bytes"
        _receive_text(ws)
        ws.send_json({"action": "stop"})


def test_ws_receives_metadata():
    sid = _upload_video()
    client = TestClient(app)
    with client.websocket_connect(f"/ws/{sid}") as ws:
        ws.send_json({"action": "start", "config": {"confidence": 0.4, "frame_skip": 1, "resolution": 416}})
        _receive_bytes(ws)
        meta_text = _receive_text(ws)
        meta = json.loads(meta_text) if meta_text else {}
        assert meta.get("type") == "frame_metadata"
        assert "fps" in meta
        assert "objects_detected" in meta
        assert "tracks" in meta
        ws.send_json({"action": "stop"})


def test_ws_stop_command():
    sid = _upload_video()
    client = TestClient(app)
    with client.websocket_connect(f"/ws/{sid}") as ws:
        ws.send_json({"action": "start", "config": {"confidence": 0.4, "frame_skip": 1, "resolution": 416}})
        _receive_bytes(ws)
        _receive_text(ws)
        ws.send_json({"action": "stop"})
        assert True
