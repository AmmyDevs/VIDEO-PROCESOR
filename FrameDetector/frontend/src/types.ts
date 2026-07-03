export interface Track {
  track_id: number;
  class: string;
  confidence: number;
  bbox: [number, number, number, number];
}

export interface DetectionConfig {
  confidence: number;
  frameSkip: number;
  resolution: number;
}

export interface UploadResponse {
  session_id: string;
  filename: string;
  size_bytes: number;
  message: string;
}

export interface FrameMetadata {
  type: "frame_metadata";
  fps: number;
  objects_detected: number;
  tracks: Track[];
}

export type ConnectionStatus =
  | "idle"
  | "uploading"
  | "connected"
  | "detecting"
  | "disconnected"
  | "error";
