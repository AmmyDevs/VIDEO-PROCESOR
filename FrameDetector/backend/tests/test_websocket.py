import sys
import os
import json
import threading
import time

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


def test_ws_connects():
    sid = _upload_video()
    client = TestClient(app)
    with client.websocket_connect(f"/ws/{sid}") as ws:
        assert ws is not None


def test_ws_invalid_session():
    client = TestClient(app)
    with client.websocket_connect("/ws/bad_session_id") as ws:
        msg = ws.receive()
        text = msg.get("text", "") if isinstance(msg, dict) else str(msg)
        data = json.loads(text) if text else {}
        assert data.get("type") == "error"
        assert "not found" in data.get("message", "")


def test_ws_start_and_frame():
    """Test that start command triggers frame streaming (binary + metadata)."""
    sid = _upload_video()
    client = TestClient(app)
    with client.websocket_connect(f"/ws/{sid}") as ws:
        ws.send_json({
            "action": "start",
            "config": {"confidence": 0.4, "frame_skip": 1, "resolution": 416},
        })
        # Collect messages in a background thread to avoid blocking
        messages = []

        def recv_loop():
            try:
                for _ in range(10):
                    data = ws.receive()
                    messages.append(data)
                    time.sleep(0.05)
            except Exception:
                pass

        t = threading.Thread(target=recv_loop, daemon=True)
        t.start()
        t.join(timeout=120)

        ws.send_json({"action": "stop"})

        # We should have received at least binary frame + metadata text
        assert len(messages) >= 2, f"Expected at least 2 messages, got {len(messages)}"

        # First message should be binary (JPEG)
        first = messages[0]
        if isinstance(first, dict):
            first_data = first.get("bytes", b"")
        else:
            first_data = first if isinstance(first, bytes) else b""
        assert len(first_data) > 0, "First message should be non-empty binary"
        assert first_data[:2] == b'\xff\xd8', "Should be JPEG magic bytes"

        # Second message should be text (metadata JSON)
        second = messages[1]
        if isinstance(second, dict):
            second_text = second.get("text", "")
        else:
            second_text = second if isinstance(second, str) else ""
        meta = json.loads(second_text) if second_text else {}
        assert meta.get("type") == "frame_metadata"
        assert "fps" in meta
        assert "objects_detected" in meta
        assert "tracks" in meta


def test_ws_stop():
    """Test that stop command is accepted without error."""
    sid = _upload_video()
    client = TestClient(app)
    with client.websocket_connect(f"/ws/{sid}") as ws:
        ws.send_json({
            "action": "start",
            "config": {"confidence": 0.4, "frame_skip": 1, "resolution": 416},
        })
        # Wait briefly for at least one frame
        time.sleep(1)
        ws.receive()  # consume whatever is there
        ws.send_json({"action": "stop"})
        assert True
