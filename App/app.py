import streamlit as st
import cv2
import numpy as np
from detector import detect
from utils import draw_detections, preprocess
from streamlit_webrtc import webrtc_streamer, VideoTransformerBase, RTCConfiguration
import av
import time

st.set_page_config(page_title="G4 Detector", layout="wide")
st.title("G4 Detector — Object Detection + Tracking")
st.markdown("YOLOv8n + ByteTrack on COCO (80 classes). CPU-only, browser-based.")

# ── Sidebar Controls ──────────────────────────────────────────────
st.sidebar.header("Detection Settings")

MODE = st.sidebar.radio(
    "Mode",
    ["Detection + Tracking", "Detection Only"],
    index=0,
)

CONF_THRESHOLD = st.sidebar.slider("Confidence threshold", 0.1, 1.0, 0.4, 0.05)
FRAME_SKIP = st.sidebar.slider("Frame skip (process every Nth)", 1, 10, 1)
RESOLUTION = st.sidebar.selectbox("Input resolution", [320, 416, 512, 640], index=1)

TRACK = MODE == "Detection + Tracking"

# ── Stats Placeholders ────────────────────────────────────────────
st.sidebar.divider()
st.sidebar.subheader("Live Stats")
fps_placeholder = st.sidebar.empty()
objects_placeholder = st.sidebar.empty()
tracks_placeholder = st.sidebar.empty()
track_list_placeholder = st.sidebar.empty()

# ── Input Mode ────────────────────────────────────────────────────
mode = st.radio("Input source", ["Upload Video", "Live Webcam"], horizontal=True)


# ── Webcam Transformer ────────────────────────────────────────────
class DetectionTransformer(VideoTransformerBase):
    def __init__(self):
        self.frame_count = 0
        self.fps = 0.0
        self.fps_timer = time.time()
        self.fps_frame_count = 0

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_ndarray(format="bgr24")
        self.frame_count += 1
        self.fps_frame_count += 1

        if self.frame_count % FRAME_SKIP != 0:
            return av.VideoFrame.from_ndarray(img, format="bgr24")

        resized, _ = preprocess(img, RESOLUTION)
        detections = detect(resized, conf=CONF_THRESHOLD, track=TRACK, imgsz=RESOLUTION)
        annotated = draw_detections(img, detections)

        now = time.time()
        if now - self.fps_timer >= 1.0:
            self.fps = self.fps_frame_count / (now - self.fps_timer + 0.001)
            self.fps_timer = now
            self.fps_frame_count = 0

        fps_placeholder.metric("FPS", f"{self.fps:.1f}")
        objects_placeholder.metric("Objects", len(detections))

        if TRACK:
            track_ids = {d.get("track_id") for d in detections if d.get("track_id") is not None}
            tracks_placeholder.metric("Tracks", len(track_ids))
            _update_track_list(detections)

        return av.VideoFrame.from_ndarray(annotated, format="bgr24")


# ── File Upload Mode ──────────────────────────────────────────────
if mode == "Upload Video":
    uploaded = st.file_uploader("Upload a video file", type=["mp4", "avi", "mov", "mkv", "webm"])

    if uploaded:
        tfile = f"/tmp/uploaded_{uploaded.name}"
        with open(tfile, "wb") as f:
            f.write(uploaded.read())

        cap = cv2.VideoCapture(tfile)
        if not cap.isOpened():
            st.error("Failed to open video file.")
        else:
            stframe = st.empty()
            fps_display = st.empty()
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            progress = st.progress(0)
            frame_idx = 0
            fps_timer = time.time()
            fps_frame_count = 0
            measured_fps = 0.0

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                frame_idx += 1
                progress.progress(min(frame_idx / total_frames, 1.0))

                if frame_idx % FRAME_SKIP != 0:
                    continue

                fps_frame_count += 1
                resized, _ = preprocess(frame, RESOLUTION)
                detections = detect(resized, conf=CONF_THRESHOLD, track=TRACK, imgsz=RESOLUTION)
                annotated = draw_detections(frame, detections)
                stframe.image(annotated, channels="BGR", use_container_width=True)

                now = time.time()
                if now - fps_timer >= 1.0:
                    measured_fps = fps_frame_count / (now - fps_timer + 0.001)
                    fps_timer = now
                    fps_frame_count = 0

                track_count = 0
                if TRACK:
                    track_ids = {d.get("track_id") for d in detections if d.get("track_id") is not None}
                    track_count = len(track_ids)
                    _update_track_list(detections)

                info_parts = [f"Frame {frame_idx}/{total_frames}", f"{len(detections)} objects"]
                if TRACK:
                    info_parts.append(f"{track_count} tracks")
                info_parts.append(f"{measured_fps:.1f} FPS")
                fps_display.text(" | ".join(info_parts))

            cap.release()
            progress.progress(1.0)
            st.success(f"Processing complete. {frame_idx} frames processed.")

# ── Webcam Mode ───────────────────────────────────────────────────
elif mode == "Live Webcam":
    st.info("Click Start to begin webcam detection.")

    webrtc_streamer(
        key="detection",
        video_transformer_factory=DetectionTransformer,
        rtc_configuration=RTCConfiguration(
            {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
        ),
        media_stream_constraints={"video": True, "audio": False},
    )


# ── Track List Renderer ───────────────────────────────────────────
def _update_track_list(detections):
    if not TRACK:
        return
    active = [d for d in detections if d.get("track_id") is not None]
    if not active:
        track_list_placeholder.caption("No active tracks")
        return

    lines = []
    for d in sorted(active, key=lambda x: x["track_id"]):
        tid = d["track_id"]
        label = d["label"]
        conf = d["confidence"]
        lines.append(f"**#{tid}** {label} — {conf:.0%}")

    track_list_placeholder.markdown("\n\n".join(lines))
