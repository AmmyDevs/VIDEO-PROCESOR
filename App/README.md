# Video Object Detection — Model A

Real-time object detection in the browser using YOLOv8n (COCO pretrained, 80 classes).

## Requirements

- Python 3.9+
- pip
- ffmpeg (optional, for wider video codec support)

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

On first run, `ultralytics` downloads `yolov8n.pt` (~6MB) automatically.

## Run

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`.

## Usage

1. Choose **Upload Video** or **Live Webcam** mode.
2. Adjust confidence threshold and frame skip in the sidebar if performance is low.
3. For CPU-only hardware, start with resolution 320 or 416 and frame skip 2–3.

## Test Videos

Place `.mp4` files in `sample_videos/` or use the samples provided in `../samples/`.
