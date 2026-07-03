import { useCallback, useState } from "react";
import { Upload, FileVideo, AlertCircle } from "lucide-react";
import { ALLOWED_FORMATS, MAX_FILE_SIZE } from "../lib/constants";

interface UploadZoneProps {
  onFileSelect: (file: File) => void;
}

export function UploadZone({ onFileSelect }: UploadZoneProps) {
  const [dragOver, setDragOver] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const validate = useCallback((file: File): boolean => {
    const ext = "." + file.name.split(".").pop()?.toLowerCase();
    if (!ALLOWED_FORMATS.includes(ext)) {
      setError(`Invalid format "${ext}". Accepted: ${ALLOWED_FORMATS.join(", ")}`);
      return false;
    }
    if (file.size > MAX_FILE_SIZE) {
      setError(`File too large (${(file.size / 1024 / 1024).toFixed(0)}MB). Max: 500MB`);
      return false;
    }
    setError(null);
    return true;
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragOver(false);
      const file = e.dataTransfer.files[0];
      if (file && validate(file)) {
        onFileSelect(file);
      }
    },
    [onFileSelect, validate],
  );

  const handleInput = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file && validate(file)) {
        onFileSelect(file);
      }
    },
    [onFileSelect, validate],
  );

  return (
    <div className="space-y-4">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        className={`
          relative flex flex-col items-center justify-center gap-4 p-12
          border-2 border-dashed rounded-2xl transition-all cursor-pointer
          ${dragOver ? "border-sahara-400 bg-sahara-400/5 scale-[1.02]" : "border-sahara-200 hover:border-sahara-300 bg-sahara-100/50"}
        `}
      >
        <div className={`w-16 h-16 rounded-2xl flex items-center justify-center transition-colors ${dragOver ? "bg-sahara-400 text-white" : "bg-sahara-200 text-sahara-500"}`}>
          <Upload className="w-8 h-8" />
        </div>
        <div className="text-center">
          <p className="text-sm font-medium text-sahara-700">
            Drop a video file here
          </p>
          <p className="text-xs text-sahara-600 mt-1">
            or click to browse
          </p>
        </div>
        <input
          type="file"
          accept={ALLOWED_FORMATS.join(",")}
          onChange={handleInput}
          className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
        />
      </div>

      <div className="flex items-center justify-center gap-2 text-xs text-sahara-600">
        <FileVideo className="w-3.5 h-3.5" />
        <span>
          MP4, AVI, MOV, MKV, WebM &middot; Max 500MB
        </span>
      </div>

      {error && (
        <div className="flex items-center gap-2 p-3 rounded-lg bg-red-50 text-red-700 text-xs">
          <AlertCircle className="w-4 h-4 shrink-0" />
          {error}
        </div>
      )}
    </div>
  );
}
