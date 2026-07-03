import { useStore } from "../store";

interface SampleVideosProps {
  onFileSelect: (file: File) => void;
}

const SAMPLES = [
  { name: "car.mp4", label: "Car" },
  { name: "butterfly.mp4", label: "Butterfly" },
  { name: "fire.mp4", label: "Fire" },
  { name: "greenfly.mp4", label: "Greenfly" },
];

export function SampleVideos({ onFileSelect }: SampleVideosProps) {
  const setStatus = useStore((s) => s.setStatus);

  const loadSample = async (name: string) => {
    try {
      setStatus("uploading");
      const res = await fetch(`/sample_videos/${name}`);
      if (!res.ok) throw new Error("Sample not found");
      const blob = await res.blob();
      const file = new File([blob], name, { type: "video/mp4" });
      onFileSelect(file);
    } catch {
      setStatus("idle");
    }
  };

  return (
    <div className="text-center">
      <p className="text-xs text-sahara-600 mb-2">Or try a sample:</p>
      <div className="flex justify-center gap-2">
        {SAMPLES.map((s) => (
          <button
            key={s.name}
            onClick={() => loadSample(s.name)}
            className="px-3 py-1 text-xs rounded-full border border-sahara-200 text-sahara-600 hover:bg-sahara-100 hover:border-sahara-300 transition-colors"
          >
            {s.label}
          </button>
        ))}
      </div>
    </div>
  );
}
