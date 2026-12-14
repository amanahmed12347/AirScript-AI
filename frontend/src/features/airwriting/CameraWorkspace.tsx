import { useRef, useState } from "react";
import { Activity, Camera, ScanLine } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { getPreferences } from "@/services/persistence";
import { resolutions, useCamera } from "./useCamera";
import { usePreviewMetrics } from "./usePreviewMetrics";
import { modes, useVision, type Mode } from "./useVision";

const cameraLabels = {
  idle: "Camera off",
  requesting: "Waiting for permission",
  starting: "Starting camera",
  active: "Camera live",
  stopping: "Stopping camera",
  error: "Camera unavailable",
};
const connectionLabels = {
  off: "Processing off",
  connecting: "Connecting to OpenCV",
  connected: "OpenCV connected",
  retrying: "Reconnecting to OpenCV",
  offline: "OpenCV disconnected",
};

export function CameraWorkspace() {
  const output = useRef<HTMLCanvasElement>(null);
  const [video, camera] = useCamera();
  const [device, setDevice] = useState("");
  const [preset, setPreset] = useState(1);
  const [mirror, setMirror] = useState(true);
  const [processing, setProcessing] = useState(false);
  const [mode, setMode] = useState<Mode>("ORIGINAL");
  const [rate, setRate] = useState(10);
  const active = camera.state === "active";
  const transitioning = ["requesting", "starting", "stopping"].includes(
    camera.state,
  );
  const preference = useQuery({
    queryKey: ["workspace-preferences"],
    queryFn: ({ signal }) => getPreferences(signal),
    networkMode: "always",
    retry: false,
  });
  const facing = preference.data?.camera_preference ?? "system";
  const browser = usePreviewMetrics(active, video);
  const vision = useVision(active && processing, mode, rate, video, output);

  function stop() {
    setProcessing(false);
    camera.stop();
  }

  function changeCamera(nextDevice: string, nextPreset: number) {
    setDevice(nextDevice);
    setPreset(nextPreset);
    if (active) void camera.start(nextDevice, resolutions[nextPreset], facing);
  }

  const measurements = [
    [
      "Capture resolution",
      browser.width ? `${browser.width} × ${browser.height}` : "—",
    ],
    ["Preview FPS", browser.fps === null ? "—" : browser.fps.toFixed(1)],
    ["Sent FPS", vision.metrics.sentFps.toFixed(1)],
    ["Processed FPS", vision.metrics.processedFps.toFixed(1)],
    [
      "Mean OpenCV latency",
      vision.metrics.processed
        ? `${vision.metrics.processing.toFixed(1)} ms`
        : "—",
    ],
    [
      "Mean round-trip",
      vision.metrics.processed
        ? `${vision.metrics.roundTrip.toFixed(1)} ms`
        : "—",
    ],
    ["Frames processed", vision.metrics.processed],
    ["Frames skipped", vision.metrics.skipped],
  ] as const;

  return (
    <>
      <div className="page-heading">
        <h1>Air Writing</h1>
        <p>Preview your camera and inspect frames processed on this device.</p>
        <div className="vision-status" aria-live="polite">
          <span>{cameraLabels[camera.state]}</span>
          <span>{connectionLabels[vision.connection]}</span>
          <span>Local execution</span>
        </div>
      </div>

      <div className="vision-grid">
        <section className="panel" aria-labelledby="camera-heading">
          <div className="panel-heading">
            <span className="service-icon">
              <Camera size={18} />
            </span>
            <div>
              <h2 id="camera-heading">Camera preview</h2>
              <p>Video stays on this device.</p>
            </div>
          </div>
          <div className="vision-screen">
            <video
              aria-label="Live camera preview"
              ref={video}
              muted
              playsInline
              autoPlay
              className={mirror ? "vision-mirrored" : undefined}
              hidden={!active}
            />
            {!active && <p>{cameraLabels[camera.state]}</p>}
          </div>
          <div className="vision-controls">
            <label>
              Camera
              <select
                aria-label="Camera"
                value={device}
                disabled={transitioning}
                onChange={(e) => changeCamera(e.target.value, preset)}
              >
                <option value="">Default camera</option>
                {camera.devices.map((input, index) => (
                  <option key={input.deviceId} value={input.deviceId}>
                    {input.label || `Camera ${index + 1}`}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Resolution
              <select
                value={preset}
                disabled={transitioning}
                onChange={(e) => changeCamera(device, Number(e.target.value))}
              >
                {resolutions.map((item, index) => (
                  <option key={item.label} value={index}>
                    {item.label}
                  </option>
                ))}
              </select>
            </label>
            <label className="vision-toggle">
              <input
                type="checkbox"
                checked={mirror}
                onChange={(e) => setMirror(e.target.checked)}
              />{" "}
              Mirror preview
            </label>
            {active || transitioning ? (
              <Button variant="outline" onClick={stop}>
                Stop camera
              </Button>
            ) : (
              <Button
                onClick={() =>
                  void camera.start(device, resolutions[preset], facing)
                }
              >
                {camera.state === "error" ? "Retry camera" : "Start camera"}
              </Button>
            )}
            {camera.error && (
              <p className="vision-message" role="alert">
                {camera.error}
              </p>
            )}
          </div>
        </section>

        <section className="panel" aria-labelledby="processed-heading">
          <div className="panel-heading">
            <span className="service-icon">
              <ScanLine size={18} />
            </span>
            <div>
              <h2 id="processed-heading">Processed preview</h2>
              <p>OpenCV diagnostics</p>
            </div>
          </div>
          <div className="vision-screen">
            <canvas
              ref={output}
              aria-label="Processed frame"
              hidden={!vision.painted}
            />
            {!vision.painted && (
              <p>
                {processing && active
                  ? "Waiting for a processed frame…"
                  : "Enable processing to see frames."}
              </p>
            )}
          </div>
          <div className="vision-controls">
            <label>
              Processing mode
              <select
                value={mode}
                onChange={(e) => setMode(e.target.value as Mode)}
              >
                {Object.entries(modes).map(([value, label]) => (
                  <option key={value} value={value}>
                    {label}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Processing rate
              <select
                value={rate}
                onChange={(e) => setRate(Number(e.target.value))}
              >
                {[5, 10, 15].map((fps) => (
                  <option key={fps} value={fps}>
                    {fps} FPS
                  </option>
                ))}
              </select>
            </label>
            <Button
              variant={processing ? "outline" : "default"}
              disabled={!active}
              onClick={() => setProcessing(!processing)}
            >
              {processing ? "Disable processing" : "Enable processing"}
            </Button>
            {vision.message && (
              <p className="vision-message" role="status">
                {vision.message}
              </p>
            )}
          </div>
        </section>
      </div>
      <section
        className="panel vision-diagnostics"
        aria-labelledby="vision-diagnostics"
      >
        <div className="panel-heading">
          <span className="service-icon">
            <Activity size={18} />
          </span>
          <div>
            <h2 id="vision-diagnostics">Camera diagnostics</h2>
            <p>{connectionLabels[vision.connection]}</p>
          </div>
        </div>
        <dl>
          {measurements.map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
      </section>
      <p className="vision-future">
        Hand tracking and handwriting are planned for phases 4–6.
      </p>
    </>
  );
}
