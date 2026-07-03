import { Play, Square, RotateCcw } from "lucide-react";
import { Button } from "./ui/Button";
import { Slider } from "./ui/Slider";
import { Select } from "./ui/Select";
import { useStore } from "../store";

export function ControlsPanel() {
  const config = useStore((s) => s.config);
  const status = useStore((s) => s.status);
  const updateConfig = useStore((s) => s.updateConfig);
  const setStatus = useStore((s) => s.setStatus);
  const reset = useStore((s) => s.reset);

  const isDetecting = status === "detecting";
  const isConnected = status === "connected" || status === "detecting";

  const handleStart = () => {
    setStatus("detecting");
  };

  const handleStop = () => {
    setStatus("connected");
  };

  const handleReset = () => {
    reset();
  };

  return (
    <div className="space-y-4 p-4 bg-white rounded-xl border border-sahara-200">
      <h3 className="text-sm font-semibold text-sahara-700">Controls</h3>

      <Slider
        label="Confidence"
        value={config.confidence}
        min={0.1}
        max={1.0}
        step={0.05}
        onChange={(v) => updateConfig({ confidence: v })}
      />

      <Slider
        label="Frame Skip"
        value={config.frameSkip}
        min={1}
        max={10}
        step={1}
        onChange={(v) => updateConfig({ frameSkip: v })}
      />

      <Select
        label="Resolution"
        value={config.resolution}
        onChange={(e) => updateConfig({ resolution: Number(e.target.value) })}
        options={[
          { value: 320, label: "320px (fastest)" },
          { value: 416, label: "416px (balanced)" },
          { value: 512, label: "512px (quality)" },
          { value: 640, label: "640px (best)" },
        ]}
      />

      <div className="flex gap-2 pt-2">
        {!isDetecting ? (
          <Button
            variant="primary"
            size="sm"
            className="flex-1"
            onClick={handleStart}
            disabled={!isConnected}
          >
            <Play className="w-3.5 h-3.5" />
            Start
          </Button>
        ) : (
          <Button
            variant="danger"
            size="sm"
            className="flex-1"
            onClick={handleStop}
          >
            <Square className="w-3.5 h-3.5" />
            Stop
          </Button>
        )}
        <Button
          variant="secondary"
          size="sm"
          onClick={handleReset}
        >
          <RotateCcw className="w-3.5 h-3.5" />
          Reset
        </Button>
      </div>
    </div>
  );
}
