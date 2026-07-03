import { useStore } from "./store";
import { Header } from "./components/Header";
import { Footer } from "./components/Footer";
import { UploadView } from "./components/UploadView";
import { DetectionWorkspace } from "./components/DetectionWorkspace";

export default function App() {
  const status = useStore((s) => s.status);
  const sessionId = useStore((s) => s.sessionId);

  const showUpload = status === "idle" || status === "uploading" || !sessionId;

  return (
    <div className="min-h-screen flex flex-col bg-sahara-50">
      <Header />
      {showUpload ? <UploadView /> : <DetectionWorkspace />}
      <Footer />
    </div>
  );
}
