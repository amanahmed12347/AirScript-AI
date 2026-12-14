import { useRef, useState } from "react";
import { Activity, Camera, Hand, ScanLine } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { getPreferences } from "@/services/persistence";
import { getVisionCapabilities } from "@/services/vision";
import {
  handStatusLabels,
  preferredHands,
  smoothingLevels,
  type HandFrame,
  type PreferredHand,
  type SmoothingLevel,
} from "./handLandmarks";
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

function handError(frame: HandFrame | null) {
  switch (frame?.error) {
    case "model_missing":
      return "The pinned hand model is missing. Install it with scripts/setup_hand_model.py.";
    case "model_invalid":
      return "The hand model failed its SHA-256 check. Reinstall the pinned model.";
    case "mediapipe_unavailable":
      return "MediaPipe is unavailable in this Python environment.";
    case "hand_tracking_disabled":
      return "Hand tracking is disabled by the local server configuration.";
    case "hand_tracking_busy":
      return "Another vision connection is already using hand tracking.";
    case "inference_failed":
    case "initialization_failed":
      return "Hand inference failed. The tracker will retry after two seconds.";
    default:
      return frame?.error ? "Hand tracking reported an error." : "";
  }
}

export function CameraWorkspace() {
  const output = useRef<HTMLCanvasElement>(null);
  const overlay = useRef<HTMLCanvasElement>(null);
  const [video, camera] = useCamera();
  const [device, setDevice] = useState("");
  const [preset, setPreset] = useState(1);
  const [mirror, setMirror] = useState(true);
  const [processing, setProcessing] = useState(false);
  const [mode, setMode] = useState<Mode>("ORIGINAL");
  const [rate, setRate] = useState(10);
  const [handEnabled, setHandEnabled] = useState(false);
  const [handChoice, setHandChoice] = useState<PreferredHand | null>(null);
  const [maxHands, setMaxHands] = useState<1 | 2>(1);
  const [smoothingLevel, setSmoothingLevel] =
    useState<SmoothingLevel>("MEDIUM");
  const [showLandmarks, setShowLandmarks] = useState(true);
  const [showSkeleton, setShowSkeleton] = useState(true);
  const [highlightIndex, setHighlightIndex] = useState(true);
  const [trackingReset, setTrackingReset] = useState(0);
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
  const capabilities = useQuery({
    queryKey: ["vision-capabilities"],
    queryFn: ({ signal }) => getVisionCapabilities(signal),
    networkMode: "always",
    retry: false,
  });
  const facing = preference.data?.camera_preference ?? "system";
  const savedHand = preference.data?.preferred_hand;
  const preferredHand: PreferredHand =
    handChoice ?? (savedHand ? (savedHand.toUpperCase() as PreferredHand) : "RIGHT");
  const browser = usePreviewMetrics(active, video);
  const vision = useVision(
    active && processing,
    mode,
    rate,
    video,
    output,
    overlay,
    { enabled: handEnabled, preferredHand, maxHands, smoothingLevel },
    trackingReset,
  );
  const handCapability = capabilities.data?.hand_tracking;
  const handReady = Boolean(
    handCapability?.enabled &&
      handCapability.supported &&
      handCapability.model_present &&
      handCapability.model_verified,
  );
  const handUnavailable = capabilities.isError
    ? "Vision capabilities could not be loaded from Django."
    : capabilities.data && !handReady
      ? handCapability?.model_present === false
        ? "Install the pinned hand model before enabling tracking."
        : "Hand tracking is unavailable in the current local runtime."
      : "";
  const frame = vision.handFrame;
  const error = handError(frame);
  const writingHand = frame?.hands.find(({ tracking_id }) => tracking_id === frame.active_hand_id);
  const index = writingHand?.index_tip;
  const coordinates = (x?: number, y?: number) =>
    Number.isFinite(x) && Number.isFinite(y) ? `${x!.toFixed(3)}, ${y!.toFixed(3)}` : "—";
  const handStatus = handEnabled
    ? frame
      ? handStatusLabels[frame.status]
      : processing ? handStatusLabels.initializing : "Waiting for processing"
    : "Hand tracking off";

  function stop() {
    setProcessing(false);
    setHandEnabled(false);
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
      "Mean server processing",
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
    ["Hand status", handStatus],
    ["Hands detected", frame?.hands_detected ?? 0],
    ["Active hand", writingHand ? `${writingHand.handedness} #${writingHand.tracking_id}` : "—"],
    ["Handedness score", writingHand?.handedness_score.toFixed(3) ?? "—"],
    ["Index X, Y", coordinates(index?.raw_x, index?.raw_y)],
    ["Smoothed index X, Y", coordinates(index?.smoothed_x, index?.smoothed_y)],
    ["Tracking FPS", frame ? vision.metrics.processedFps.toFixed(1) : "—"],
    ["Model asset", handCapability?.model_verified ? "Verified" : "Unavailable"],
    [
      "Hand inference",
      frame?.inference_ms === undefined
        ? "—"
        : `${frame.inference_ms.toFixed(1)} ms`,
    ],
    [
      "Landmark schema",
      frame ? `v${frame.schema_version} / ${frame.hands[0]?.landmarks.length ?? 0} points` : "—",
    ],
    [
      "Preferred hand",
      frame
        ? frame.preferred_hand_available
          ? "Available"
          : "Not visible"
        : "—",
    ],
  ] as const;

  return (
    <>
      <div className="page-heading">
        <h1>Air Writing</h1>
        <p>
          Preview your camera, inspect local OpenCV frames and track one or two
          hands.
        </p>
        <div className="vision-status" aria-live="polite">
          <span>{cameraLabels[camera.state]}</span>
          <span>{connectionLabels[vision.connection]}</span>
          <span>{handStatus}</span>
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
              <p>OpenCV and hand landmark overlay</p>
            </div>
          </div>
          <div className="vision-screen">
            <div className="vision-canvas-stack">
              <canvas
                ref={output}
                aria-label="Processed frame"
                className={mirror ? "vision-mirrored" : undefined}
                hidden={!vision.painted}
              />
              <canvas
                ref={overlay}
                aria-label="Hand landmarks overlay"
                data-mirrored={mirror}
                data-landmarks={showLandmarks}
                data-skeleton={showSkeleton}
                data-index={highlightIndex}
                hidden={!vision.painted || !handEnabled}
              />
            </div>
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
            <label className="vision-toggle">
              <input
                type="checkbox"
                aria-label="Enable hand tracking"
                checked={handEnabled}
                disabled={!active || !handReady}
                onChange={(e) => setHandEnabled(e.target.checked)}
              />{" "}
              <Hand size={14} /> Hand tracking
            </label>
            <label>
              Preferred hand
              <select
                aria-label="Preferred hand"
                value={preferredHand}
                disabled={!handEnabled}
                onChange={(e) =>
                  setHandChoice(e.target.value as PreferredHand)
                }
              >
                {preferredHands.map((value) => (
                  <option key={value} value={value}>
                    {value === "AUTO" ? "Automatic" : value.toLowerCase()}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Maximum hands
              <select
                aria-label="Maximum hands"
                value={maxHands}
                disabled={!handEnabled}
                onChange={(e) => setMaxHands(Number(e.target.value) as 1 | 2)}
              >
                <option value={1}>One hand</option>
                <option value={2}>Two hands</option>
              </select>
            </label>
            <label>
              Landmark smoothing
              <select
                aria-label="Landmark smoothing"
                value={smoothingLevel}
                disabled={!handEnabled}
                onChange={(e) =>
                  setSmoothingLevel(e.target.value as SmoothingLevel)
                }
              >
                {smoothingLevels.map((value) => (
                  <option key={value} value={value}>
                    {value}
                  </option>
                ))}
              </select>
            </label>
            {handEnabled && (
              <>
                <label className="vision-toggle">
                  <input type="checkbox" checked={showLandmarks}
                    onChange={(event) => setShowLandmarks(event.target.checked)} />
                  Show landmarks
                </label>
                <label className="vision-toggle">
                  <input type="checkbox" checked={showSkeleton}
                    onChange={(event) => setShowSkeleton(event.target.checked)} />
                  Show skeleton
                </label>
                <label className="vision-toggle">
                  <input type="checkbox" checked={highlightIndex}
                    onChange={(event) => setHighlightIndex(event.target.checked)} />
                  Highlight index fingertip
                </label>
                <Button variant="outline" disabled={!processing}
                  onClick={() => setTrackingReset((value) => value + 1)}>
                  Reset tracking
                </Button>
              </>
            )}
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
            {handUnavailable && (
              <p className="vision-message" role="status">
                {handUnavailable}
              </p>
            )}
            {handEnabled && !processing && (
              <p className="vision-message" role="status">
                Enable processing to start hand inference.
              </p>
            )}
            {handEnabled && error && (
              <p className="vision-message" role="alert">
                {error}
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
            <p>
              {connectionLabels[vision.connection]} · {handStatus}
            </p>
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
        Hand tracking is Phase 4. Air handwriting and gesture recognition remain
        later phases.
      </p>
    </>
  );
}
