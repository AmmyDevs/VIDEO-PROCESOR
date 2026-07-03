# Model A — Object Detection (Phase 1 / Model 1)

## Tech Stack, Architecture & Implementation Plan

> This is the blueprint for the first working build: **detection only**, no tracking. It is the foundation Model B (detection + tracking) will be built on top of.

---

## 1. Project Goal

Build a browser-based application that:
- Accepts a **live webcam feed** or an **uploaded video file** as input.
- Runs real-time object detection on incoming frames using a pretrained model.
- Displays the video back to the user with bounding boxes, class labels, and confidence scores overlaid.
- Runs acceptably on **low-spec, CPU-only hardware** (target: HP EliteBook 820 G4, 8GB RAM, no dedicated GPU).

## 2. What "Success" Means for This Model

A demo run is successful if:
- The app launches and loads in a browser without manual server-side debugging.
- Both input modes (webcam, file upload) work.
- Detected objects are boxed, labeled, and scored on screen.
- Frame rate stays usable for a live demo (target: not visibly stuttering — exact FPS depends on frame-skip and resolution settings tuned during testing).
- The group can explain, live, why each library/model was chosen.

## 3. Tech Stack

| Layer | Choice | Why |
|---|---|---|
| Detection model | **YOLOv8n (nano)** via Ultralytics | Smallest YOLOv8 variant, purpose-built for low-resource/CPU inference; pretrained on COCO (80 classes) — no training required |
| Video/frame handling | **OpenCV** (`opencv-python`) | Standard for frame capture, resizing, color conversion, drawing overlays |
| Web framework | **Streamlit** | Single Python codebase generates the browser UI directly (no separate HTML/CSS/JS layer); fast to build, fits the group's Python/vibe-coding workflow |
| Browser webcam access | **streamlit-webrtc** | Gives Streamlit real browser-based webcam access (plain OpenCV `VideoCapture(0)` alone doesn't work through a browser) |
| Array/data handling | **NumPy** | Underpins OpenCV frame arrays |

**Alternative considered:** Flask + raw HTML/JS frontend, for a more explicit client-server split. Not chosen for Model 1 due to slower build time and more moving parts to debug on constrained hardware — documented here in case the module rubric later requires demonstrating an explicit frontend/backend separation.

## 4. System Architecture

```
Video Source (webcam via streamlit-webrtc, or uploaded file)
  → Frame extraction (OpenCV)
    → Preprocessing — resize to 416x416 or 320x320, color convert
      → YOLOv8n inference (Ultralytics) — boxes, classes, confidence scores
        → Post-processing — NMS, confidence threshold filtering
          → Annotation — draw boxes/labels on frame (OpenCV)
            → Display back in Streamlit UI (browser)
```

Streamlit handles the browser rendering and the Python logic in a single process, communicating over a WebSocket connection it manages internally — there is no separate frontend codebase to maintain for this model.

## 5. Project Folder Structure

```
video-object-detection/
├── app.py                  # Streamlit entry point (UI + orchestration)
├── detector.py               # YOLOv8n loading + inference logic
├── utils.py                   # preprocessing, drawing helpers
├── requirements.txt
├── models/
│   └── yolov8n.pt              # pretrained weights (auto-downloads on first run)
├── sample_videos/              # test clips for the demo
└── README.md                    # setup + run instructions
```

## 6. Requirements to Download / Install

- **Python 3.9+** (Ubuntu default Python should work; confirm version with `python3 --version`)
- **pip packages** (`requirements.txt`):
  ```
  ultralytics
  opencv-python
  streamlit
  streamlit-webrtc
  numpy
  ```
- **YOLOv8n weights** — not manually downloaded; `ultralytics` fetches `yolov8n.pt` automatically on first run (requires internet access once).
- Optional: **ffmpeg** (system package, `sudo apt install ffmpeg`) — improves compatibility with a wider range of uploaded video formats/codecs.

## 7. Implementation Plan (Step-by-Step)

1. **Environment setup** — create a virtual environment, install `requirements.txt`, confirm `yolov8n.pt` downloads and runs on a single test image.
2. **Core detector module (`detector.py`)** — load the model once, expose a function that takes a frame and returns detected boxes/classes/scores.
3. **Frame preprocessing (`utils.py`)** — resize/convert incoming frames before passing to the detector; keep this isolated so resolution can be tuned later for performance.
4. **Streamlit UI skeleton (`app.py`)** — file uploader + basic layout, no detection yet, confirm the app runs and renders in the browser.
5. **Wire file-upload path** — read uploaded video frame-by-frame with OpenCV, run through the detector, draw boxes, display output.
6. **Wire webcam path** — integrate `streamlit-webrtc`, run the same detection function on the live stream.
7. **Post-processing tuning** — apply confidence threshold and NMS, verify duplicate/noisy boxes are cleaned up.
8. **Performance pass** — introduce frame skipping (process every 2nd/3rd frame), test lower input resolutions, measure effective FPS on the actual target laptop.
9. **Testing** — run against varied sample videos (multiple objects, low light, fast motion) to check for obvious failure cases before the live demo.
10. **Polish for presentation** — confirm both input modes are demo-ready, prepare 1–2 short sample clips as a fallback in case live webcam demo has issues.

## 8. Performance Constraints & Mitigations (CPU-only, 8GB RAM)

| Constraint | Mitigation |
|---|---|
| No GPU | Use YOLOv8n (smallest variant); consider exporting to ONNX (`onnxruntime`) if inference is still too slow |
| Limited RAM | Close other heavy applications during dev/demo; avoid loading multiple model instances |
| CPU-bound inference speed | Frame skipping; lower input resolution (320–416px); confidence threshold filtering early in the pipeline |

## 9. Handoff to Model B

Once Model 1 is stable and demo-ready, Model B (detection + tracking) will:
- Reuse `detector.py` unchanged.
- Add a `tracker.py` module (e.g. ByteTrack or a lightweight centroid tracker) between post-processing and annotation.
- Extend annotation to include a persistent object ID alongside class and confidence.

A separate `Model-B-TechStack-Implementation-Plan.md` will document this once Model 1 is confirmed working.
