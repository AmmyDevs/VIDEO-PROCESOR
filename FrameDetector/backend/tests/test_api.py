import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

SAMPLE_VIDEO = os.path.join(os.path.dirname(__file__), "..", "..", "sample_videos", "car.mp4")


def test_root_serves_html():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
    assert "FrameDetector" in resp.text


def test_docs_endpoint():
    resp = client.get("/docs")
    assert resp.status_code == 200


def test_upload_video():
    with open(SAMPLE_VIDEO, "rb") as f:
        resp = client.post("/upload", files={"file": ("car.mp4", f, "video/mp4")})
    assert resp.status_code == 200
    data = resp.json()
    assert "session_id" in data
    assert data["filename"] == "car.mp4"
    assert data["message"] == "Upload successful"


def test_upload_no_file():
    resp = client.post("/upload")
    assert resp.status_code == 422


def test_upload_invalid_format():
    resp = client.post(
        "/upload",
        files={"file": ("test.txt", b"not a video", "text/plain")},
    )
    assert resp.status_code == 400


def test_get_video():
    with open(SAMPLE_VIDEO, "rb") as f:
        upload_resp = client.post("/upload", files={"file": ("car.mp4", f, "video/mp4")})
    sid = upload_resp.json()["session_id"]

    resp = client.get(f"/video/{sid}")
    assert resp.status_code == 200
    assert "video" in resp.headers.get("content-type", "")


def test_get_video_missing():
    resp = client.get("/video/nonexistent123")
    assert resp.status_code == 404
