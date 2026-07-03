export const COCO_CLASSES = [
  "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck",
  "boat", "traffic light", "fire hydrant", "stop sign", "parking meter", "bench",
  "bird", "cat", "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra",
  "giraffe", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
  "skis", "snowboard", "sports ball", "kite", "baseball bat", "baseball glove",
  "skateboard", "surfboard", "tennis racket", "bottle", "wine glass", "cup",
  "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
  "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair", "couch",
  "potted plant", "bed", "dining table", "toilet", "tv", "laptop", "mouse",
  "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
  "refrigerator", "book", "clock", "vase", "scissors", "teddy bear",
  "hair drier", "toothbrush",
] as const;

export const TRACK_COLORS = [
  "#c2652a", "#2e7d32", "#1565c0", "#6a1b9a", "#e65100",
  "#00838f", "#ad1457", "#4e342e", "#37474f", "#827717",
];

export const DEFAULT_CONFIG = {
  confidence: 0.4,
  frameSkip: 1,
  resolution: 416,
} as const;

export const ALLOWED_FORMATS = [".mp4", ".avi", ".mov", ".mkv", ".webm"];
export const MAX_FILE_SIZE = 500 * 1024 * 1024;
