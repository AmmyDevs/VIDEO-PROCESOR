import { Loader2, Video, ServerCrash } from "lucide-react";
import { UploadZone } from "./UploadZone";
import { SampleVideos } from "./SampleVideos";
import { useStore } from "../store";
import { uploadVideo } from "../services/api";

export function UploadView() {
  const status = useStore((s) => s.status);
  const backendOnline = useStore((s) => s.backendOnline);
  const setSession = useStore((s) => s.setSession);
  const setStatus = useStore((s) => s.setStatus);
  const setError = useStore((s) => s.setError);
  const isUploading = status === "uploading";

  const handleFile = async (file: File) => {
    if (!backendOnline) return; // hard gate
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

        {/* ── Backend offline gate ── */}
        {!backendOnline ? (
          <div className="flex flex-col items-center gap-4 py-10 rounded-2xl border-2 border-dashed border-red-200 bg-red-50">
            <ServerCrash className="w-10 h-10 text-red-400" />
            <div className="text-center space-y-1">
              <p className="text-sm font-semibold text-red-700">Backend is Offline</p>
              <p className="text-xs text-red-500">
                Start the FastAPI server on port 8000 before testing.
                <br />
                <code className="font-mono mt-1 inline-block">
                  uvicorn main:app --reload --port 8000
                </code>
              </p>
            </div>
          </div>
        ) : isUploading ? (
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
