import streamlit as st
import cv2
import numpy as np
from detector import detect
from utils import draw_detections, preprocess
from streamlit_webrtc import webrtc_streamer, VideoTransformerBase, RTCConfiguration
import av
import time

st.set_page_config(page_title="Object Detection", layout="wide")
st.title("Video Object Detection — Model A")
st.markdown("YOLOv8n on COCO (80 classes). CPU-only, browser-based.")

CONF_THRESHOLD = st.sidebar.slider("Confidence threshold", 0.1, 0.9, 0.4, 0.05)
FRAME_SKIP = st.sidebar.slider("Frame skip (process every Nth)", 1, 5, 1)
RESOLUTION = st.sidebar.selectbox("Input resolution", [320, 416, 640], index=1)

mode = st.radio("Input source", ["Upload Video", "Live Webcam"], horizontal=True)


class DetectionTransformer(VideoTransformerBase):
    def __init__(self):
        self.frame_count = 0

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_ndarray(format="bgr24")
        self.frame_count += 1
        if self.frame_count % FRAME_SKIP != 0:
            return av.VideoFrame.from_ndarray(img, format="bgr24")

        resized, _ = preprocess(img, RESOLUTION)
        detections = detect(resized, conf=CONF_THRESHOLD)
        annotated = draw_detections(img, detections)
        return av.VideoFrame.from_ndarray(annotated, format="bgr24")


if mode == "Upload Video":
    uploaded = st.file_uploader("Upload a video file", type=["mp4", "avi", "mov", "mkv"])
    if uploaded:
        tfile = f"/tmp/uploaded_video.mp4"
        with open(tfile, "wb") as f:
            f.write(uploaded.read())
        cap = cv2.VideoCapture(tfile)
        stframe = st.empty()
        fps_display = st.empty()
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        progress = st.progress(0)
        frame_idx = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            frame_idx += 1
            progress.progress(min(frame_idx / total_frames, 1.0))

            if frame_idx % FRAME_SKIP != 0:
                continue

            resized, _ = preprocess(frame, RESOLUTION)
            detections = detect(resized, conf=CONF_THRESHOLD)
            annotated = draw_detections(frame, detections)
            stframe.image(annotated, channels="BGR", width="stretch")
            fps_display.text(f"Frame {frame_idx}/{total_frames} | {len(detections)} objects detected")

        cap.release()
        progress.progress(1.0)
        st.success("Processing complete.")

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
