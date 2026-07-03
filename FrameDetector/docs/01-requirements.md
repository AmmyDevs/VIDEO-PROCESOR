# 01 — Requirements

## Project Overview

Model B extends Model A (detection-only) with **object tracking** — assigning a persistent ID to each detected object across frames. This demonstrates understanding of temporal continuity in video processing.

## Scope

- Everything Model A does (webcam + file upload, bounding boxes, labels, confidence scores)
- **Plus:** Persistent track ID per object across frames
- **Plus:** Backend/Frontend separation (FastAPI + Vite)
- Presented as clear "before/after" against Model A — same input, same detector, additional tracking layer

## Hardware Constraints

| Constraint | Value |
|---|---|
| Target device | HP EliteBook 820 G4 |
| RAM | 8GB |
| GPU | None (CPU-only) |
| OS | Ubuntu (Linux) |

## Success Criteria

- [ ] Backend serves detection + tracking via WebSocket
- [ ] Frontend renders annotated video with track IDs
- [ ] Track IDs persist across frames (same object = same ID)
- [ ] Both input modes work: webcam and file upload
- [ ] Frame rate ≥5 FPS at 416px on target hardware
- [ ] Backend tests pass (unit + API + WebSocket)
- [ ] Group can explain every architectural decision

## What Model B Detects

YOLOv8n pretrained on **COCO 80 classes**: person, car, dog, cat, chair, bottle, phone, etc. No custom training required.

## What Model B Tracks

ByteTrack assigns a unique integer ID to each detected object. When the same car appears in frame 1 and frame 10, it gets the same ID. When a new person enters the scene, they get a new ID. When an object exits and re-enters, ByteTrack re-associates it based on motion prediction.
