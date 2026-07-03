# Speech, Audio and Video Processing — Group 4 Assignment

## Video Processing and Object Detection

---

## 1. Assignment Overview

This assignment is delivered in two parts, mirroring how the work was actually approached:

1. **Conceptual Presentation** — the theoretical foundation of video processing and object detection, understood and articulated *before* any implementation. This establishes shared understanding across the group and gives the audience context before the demo.
2. **Practical Presentation** — a working application demonstrating video processing and object detection, built and presented across two incremental models:
   - **Model 1** — Object detection only (the baseline, functional core)
   - **Model 2** — Object detection with tracking (the advanced extension, built on top of Model 1)

The two-model structure is deliberate: Model 1 proves the group understands detection fundamentals and can ship a working, demoable system. Model 2 proves the group understands the added complexity video introduces over static images — namely, temporal continuity — and can extend a working system rather than starting over.

---

## 2. Phase 1 — Conceptual & Theoretical Foundation

### 2.1 What video processing means

A video is a sequence of frames sampled at a rate (FPS). Any operation performed "on a video" is, mechanically, an operation performed on individual frames, or on the relationship between consecutive frames. Key sub-concepts:

- **Frame extraction & sampling** — pulling individual frames from a file or live camera stream at a defined rate.
- **Color spaces** — RGB (display), grayscale (reduced computation), HSV (color-based segmentation).
- **Preprocessing** — resizing, normalization, noise reduction, contrast adjustment. Required because detection models expect fixed input dimensions and a specific data distribution.
- **Temporal information** — the property that separates video processing from single-image processing. Frame-to-frame continuity can be exploited for smoother, more consistent results (this becomes central in Model 2).

### 2.2 What object detection means

Object detection combines two tasks:

- **Classification** — identifying *what* an object is.
- **Localization** — identifying *where* it is, expressed as a bounding box (x, y, width, height).

This is distinct from:
- **Image classification** — what's in the image, with no location information.
- **Segmentation** — pixel-level masks rather than bounding boxes.

### 2.3 Two eras of object detection

**Traditional computer vision (pre-deep-learning):**
- Haar Cascades (Viola-Jones) — fast, limited to rigid, well-defined objects (e.g. faces).
- HOG + SVM — classic pedestrian detection.
- Background subtraction (MOG2, KNN) — cheap, detects motion against a static background, fails with a moving camera.
- Optical flow — estimates motion vectors between frames; supports tracking rather than detection.

**Deep learning era:**
- Two-stage detectors (R-CNN → Fast R-CNN → Faster R-CNN) — propose regions, then classify. High accuracy, slower.
- One-stage detectors (YOLO family, SSD) — predict boxes and classes in a single pass. Fast, near real-time, the practical choice for video given the frame-rate constraint.

### 2.4 Core vocabulary

| Term | Definition |
|---|---|
| Bounding box | Rectangle marking a detected object |
| Confidence score | Model's certainty a detection belongs to a class |
| IoU (Intersection over Union) | Overlap measure between predicted and ground-truth boxes |
| NMS (Non-Maximum Suppression) | Removes duplicate overlapping boxes for the same object |
| Anchor boxes | Predefined reference box shapes used during prediction |
| mAP (mean Average Precision) | Standard accuracy metric across all classes |
| FPS (Frames Per Second) | Real-time performance metric, critical for video |

### 2.5 Detection vs tracking

Detection alone re-identifies objects from scratch in every frame — it has no concept of identity persistence. **Tracking** assigns a persistent ID to an object across frames, combining detector output with motion prediction (commonly via Kalman filters, as in SORT/DeepSORT/ByteTrack). Anything requiring counting, path-following, or flicker-free identity needs detection **plus** tracking — this is the exact justification for why the assignment is split into Model 1 and Model 2.

### 2.6 The general pipeline

```
Video Source (file/webcam)
  → Frame Extraction
    → Preprocessing (resize/normalize)
      → Object Detection Model (inference)
        → Post-processing (NMS, confidence thresholding)
          → [Model 2 only: Tracking]
            → Annotation/Overlay (draw boxes, labels)
              → Output (display / save / stream)
```

### 2.7 Known challenges (worth raising in the presentation)

- Real-time constraint — accuracy vs speed tradeoff.
- Occlusion — objects partially blocked by others.
- Motion blur & lighting variation — degrades frame-to-frame detection quality.
- Small object detection / class imbalance.
- Hardware constraints — CPU vs GPU inference speed (directly relevant to this group's setup — see Model A tech stack doc).

---

## 3. Phase 2 — Practical Implementation

### 3.1 Model 1 — Object Detection (Baseline)

**Goal:** A working browser-based application that accepts either a live webcam feed or an uploaded video file, runs object detection on the incoming frames, and displays the video back with bounding boxes, class labels, and confidence scores overlaid in real time (or near real time, given hardware constraints).

**Scope:**
- Video input: webcam **and** file upload.
- Detection only — no persistent object identity across frames.
- Pretrained model (COCO classes) — no custom training required.
- Runs on CPU-only, low-spec hardware.

**Why this comes first:** It proves the full pipeline works end-to-end — input handling, preprocessing, inference, post-processing, and output rendering — before any additional complexity is introduced. Every later feature builds on this working core.

Full technical detail, tech stack, and implementation plan for this model are documented separately in `Model-A-TechStack-Implementation-Plan.md`.

### 3.2 Model 2 — Object Detection + Tracking (Extension)

**Goal:** Extend Model 1 so that each detected object retains a consistent ID across frames, enabling use cases like counting distinct objects, following a specific object's path, and eliminating box "flicker" between frames.

**Scope:**
- Everything in Model 1, plus a tracking layer (e.g. ByteTrack or a simpler centroid-based tracker, depending on performance headroom on the target hardware).
- Each bounding box gets a stable ID label in addition to class and confidence.
- Presented as a clear "before/after" against Model 1 — same input, same detector, additional tracking layer.

**Why this comes second:** Tracking depends on having reliable per-frame detections first. Attempting both simultaneously risks debugging two systems' worth of failure modes at once, which is a poor fit for the group's timeline and hardware constraints.

A dedicated tech stack and implementation plan document for Model 2 will follow the same structure as Model 1's once Model 1 is complete and stable.

---

## 4. Success Criteria

The assignment is considered successfully delivered when:

- [ ] The conceptual presentation clearly explains video processing and object detection fundamentals, in the group's own understanding, before any demo.
- [ ] Model 1 reliably detects and labels common objects (COCO classes) from both a live webcam and an uploaded file, in the browser, at usable frame rates on the group's actual hardware.
- [ ] Model 2 demonstrably adds persistent object identity across frames, shown as a clear upgrade over Model 1.
- [ ] The group can explain every architectural decision (model choice, library choice, web framework choice) and justify it against the hardware constraint.
- [ ] The presentation includes a live or recorded demo of both models.

---

## 5. Deliverables Checklist

- [ ] `Assignment.md` — this document
- [ ] `Model-A-TechStack-Implementation-Plan.md` — Model 1 blueprint
- [ ] Working Model 1 application (code + repo)
- [ ] Working Model 2 application (code + repo, built on Model 1)
- [ ] Presentation slides / demo script
- [ ] `README.md` for setup and run instructions
