import { Loader2, Video } from "lucide-react";
import { UploadZone } from "./UploadZone";
import { SampleVideos } from "./SampleVideos";
import { useStore } from "../store";
import { uploadVideo } from "../services/api";

export function UploadView() {
  const status = useStore((s) => s.status);
  const setSession = useStore((s) => s.setSession);
  const setStatus = useStore((s) => s.setStatus);
  const setError = useStore((s) => s.setError);
  const isUploading = status === "uploading";

  const handleFile = async (file: File) => {
    setStatus("uploading");
    try {
      const res = await uploadVideo(file);
      setSession(res.session_id, res.filename);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    }
  };

  return (
    <div className="flex-1 flex items-center justify-center p-6">
      <div className="w-full max-w-lg space-y-6">
        <div className="text-center space-y-2">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-sahara-300 to-sahara-400 flex items-center justify-center mx-auto">
            <Video className="w-7 h-7 text-white" />
          </div>
          <h2 className="text-xl font-bold text-sahara-700">
            Detect & Track Objects
          </h2>
          <p className="text-sm text-sahara-600">
            Upload a video to start real-time object detection with persistent tracking
          </p>
        </div>

        {isUploading ? (
          <div className="flex flex-col items-center gap-3 py-12">
            <Loader2 className="w-8 h-8 text-sahara-400 animate-spin" />
            <p className="text-sm text-sahara-600">Uploading...</p>
          </div>
        ) : (
          <>
            <UploadZone onFileSelect={handleFile} />
            <SampleVideos onFileSelect={handleFile} />
          </>
        )}
      </div>
    </div>
  );
}
