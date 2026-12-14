export const handConnections = [
  [0, 1],
  [0, 5],
  [9, 13],
  [13, 17],
  [5, 9],
  [0, 17],
  [1, 2],
  [2, 3],
  [3, 4],
  [5, 6],
  [6, 7],
  [7, 8],
  [9, 10],
  [10, 11],
  [11, 12],
  [13, 14],
  [14, 15],
  [15, 16],
  [17, 18],
  [18, 19],
  [19, 20],
] as const;

export interface Landmark {
  index: number;
  x: number;
  y: number;
  z: number;
}

export interface Fingertip {
  raw_x: number;
  raw_y: number;
  raw_z: number;
  smoothed_x: number;
  smoothed_y: number;
  in_frame: boolean;
}

export interface TrackedHand {
  tracking_id: number;
  handedness: "LEFT" | "RIGHT" | "UNKNOWN";
  handedness_score: number;
  landmarks: Landmark[];
  world_landmarks: Landmark[] | null;
  fingertips: Record<string, Fingertip>;
  index_tip: Fingertip;
  thumb_tip: Fingertip;
}

export type HandStatus =
  | "disabled"
  | "initializing"
  | "searching"
  | "tracking"
  | "lost"
  | "error";

export interface HandFrame {
  schema_version: number;
  status: HandStatus;
  hands_detected: number;
  hands: TrackedHand[];
  active_hand_id: number | null;
  preferred_hand: PreferredHand;
  preferred_hand_available: boolean;
  error: string | null;
  timestamp_ms: number;
  initialization_ms: number | null;
  inference_ms?: number;
}

export const preferredHands = ["LEFT", "RIGHT", "AUTO"] as const;
export type PreferredHand = (typeof preferredHands)[number];

export const smoothingLevels = ["OFF", "LOW", "MEDIUM", "HIGH"] as const;
export type SmoothingLevel = (typeof smoothingLevels)[number];

export interface HandTrackingOptions {
  enabled: boolean;
  preferredHand: PreferredHand;
  maxHands: 1 | 2;
  smoothingLevel: SmoothingLevel;
}

export const defaultHandTracking: HandTrackingOptions = {
  enabled: false,
  preferredHand: "RIGHT",
  maxHands: 1,
  smoothingLevel: "MEDIUM",
};

export const handStatusLabels: Record<HandStatus, string> = {
  disabled: "Hand tracking off",
  initializing: "Starting hand model",
  searching: "Searching for a hand",
  tracking: "Hand tracked",
  lost: "Hand lost, searching",
  error: "Hand tracking error",
};

function usable(value: number) {
  return Number.isFinite(value);
}

export function drawHandOverlay(
  canvas: HTMLCanvasElement,
  frame: HandFrame | null,
) {
  const context = canvas.getContext("2d");
  if (!context) return;
  context.clearRect(0, 0, canvas.width, canvas.height);
  if (!frame?.hands.length) return;
  const x = (value: number) =>
    (canvas.dataset.mirrored === "true" ? 1 - value : value) * canvas.width;
  const scale = Math.max(1, canvas.width / 640);
  const radius = 2.6 * scale;
  const line = 2.4 * scale;
  context.lineCap = "round";
  context.lineJoin = "round";
  context.font = `${Math.max(10, 12 * scale)}px Inter, system-ui, sans-serif`;
  for (const hand of frame.hands) {
    const active = hand.tracking_id === frame.active_hand_id;
    const color = active ? "#58d99a" : "#aaa2ff";
    context.strokeStyle = color;
    context.lineWidth = line;
    for (const [start, end] of canvas.dataset.skeleton === "false" ? [] : handConnections) {
      const first = hand.landmarks[start];
      const second = hand.landmarks[end];
      if (!first || !second) continue;
      if (!usable(first.x) || !usable(first.y) || !usable(second.x) || !usable(second.y))
        continue;
      context.beginPath();
      context.moveTo(x(first.x), first.y * canvas.height);
      context.lineTo(x(second.x), second.y * canvas.height);
      context.stroke();
    }
    for (const landmark of canvas.dataset.landmarks === "false" ? [] : hand.landmarks) {
      if (!usable(landmark.x) || !usable(landmark.y)) continue;
      context.beginPath();
      context.arc(
        x(landmark.x),
        landmark.y * canvas.height,
        radius,
        0,
        Math.PI * 2,
      );
      context.fillStyle = "#f4f4f5";
      context.fill();
      context.strokeStyle = "#0d0e12";
      context.lineWidth = Math.max(1, scale);
      context.stroke();
    }
    const thumb = hand.thumb_tip;
    if (thumb && usable(thumb.raw_x) && usable(thumb.raw_y)) {
      context.beginPath();
      context.arc(
        x(thumb.raw_x),
        thumb.raw_y * canvas.height,
        5 * scale,
        0,
        Math.PI * 2,
      );
      context.strokeStyle = "#ff8e9c";
      context.lineWidth = 2 * scale;
      context.stroke();
    }
    const index = hand.index_tip;
    const indexX = index?.smoothed_x ?? index?.raw_x;
    const indexY = index?.smoothed_y ?? index?.raw_y;
    if (canvas.dataset.index !== "false" && index && usable(indexX) && usable(indexY)) {
      context.beginPath();
      context.arc(
        x(indexX),
        indexY * canvas.height,
        8 * scale,
        0,
        Math.PI * 2,
      );
      context.strokeStyle = active ? "#f4b860" : "#aaa2ff";
      context.lineWidth = 2.5 * scale;
      context.stroke();
    }
    const wrist = hand.landmarks[0];
    if (wrist && usable(wrist.x) && usable(wrist.y)) {
      context.fillStyle = active ? "#58d99a" : "#aaa2ff";
      context.fillText(
        `${hand.handedness === "UNKNOWN" ? "Hand" : hand.handedness} ${hand.tracking_id}`,
        x(wrist.x) + 8 * scale,
        wrist.y * canvas.height - 7 * scale,
      );
    }
  }
}
