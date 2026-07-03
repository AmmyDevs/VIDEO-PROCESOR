import { useStore } from "./store";
import { Header } from "./components/Header";
import { Footer } from "./components/Footer";
import { UploadView } from "./components/UploadView";
import { DetectionWorkspace } from "./components/DetectionWorkspace";
import { AlertCircle, X } from "lucide-react";
import { useHealthCheck } from "./services/healthCheck";

export default function App() {
  // Kick off backend health polling — runs for the lifetime of the app
  useHealthCheck();

  const status = useStore((s) => s.status);
  const sessionId = useStore((s) => s.sessionId);
  const error = useStore((s) => s.error);
  const setError = useStore((s) => s.setError);

  const showUpload = status === "idle" || status === "uploading" || !sessionId;

  return (
    <div className="min-h-screen flex flex-col bg-sahara-50">
      <Header />

      {/* Global error banner */}
      {error && (
        <div className="mx-4 mt-3 flex items-center gap-3 p-3 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span className="flex-1">{error}</span>
          <button
            onClick={() => setError(null)}
            className="shrink-0 p-0.5 rounded hover:bg-red-100 transition-colors"
            aria-label="Dismiss error"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {showUpload ? <UploadView /> : <DetectionWorkspace />}
      <Footer />
    </div>
  );
}

