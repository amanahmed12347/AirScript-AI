import { describe, expect, it, vi } from "vitest";
import {
  drawHandOverlay,
  handConnections,
  type HandFrame,
  type Landmark,
} from "@/features/airwriting/handLandmarks";

function context() {
  return {
    clearRect: vi.fn(),
    beginPath: vi.fn(),
    moveTo: vi.fn(),
    lineTo: vi.fn(),
    stroke: vi.fn(),
    arc: vi.fn(),
    fill: vi.fn(),
    fillText: vi.fn(),
    lineCap: "",
    lineJoin: "",
    font: "",
    strokeStyle: "",
    fillStyle: "",
    lineWidth: 1,
  };
}

function frame(x = 0.5): HandFrame {
  const landmarks: Landmark[] = Array.from({ length: 21 }, (_, index) => ({
    index,
    x: 0.3 + index * 0.01,
    y: 0.4 + index * 0.01,
    z: -0.1,
  }));
  landmarks[8] = { index: 8, x, y: 0.3, z: -0.1 };
  const tip = (rawX: number) => ({
    raw_x: rawX,
    raw_y: 0.3,
    raw_z: -0.1,
    smoothed_x: rawX,
    smoothed_y: 0.3,
    in_frame: true,
  });
  return {
    schema_version: 1,
    status: "tracking",
    hands_detected: 1,
    active_hand_id: 1,
    preferred_hand: "RIGHT",
    preferred_hand_available: true,
    error: null,
    timestamp_ms: 1200,
    initialization_ms: 20,
    inference_ms: 4,
    hands: [
      {
        tracking_id: 1,
        handedness: "RIGHT",
        handedness_score: 0.98,
        landmarks,
        world_landmarks: null,
        fingertips: { index: tip(x), thumb: tip(0.2) },
        index_tip: tip(x),
        thumb_tip: tip(0.2),
      },
    ],
  };
}

describe("hand overlay", () => {
  it("uses the documented 21-point topology", () => {
    expect(handConnections).toHaveLength(21);
    expect(Math.max(...handConnections.flat())).toBe(20);
  });

  it("draws every connection, point, label and fingertip marker", () => {
    const calls = context();
    const canvas = {
      width: 640,
      height: 480,
      dataset: { mirrored: "true" },
      getContext: () => calls,
    } as unknown as HTMLCanvasElement;
    drawHandOverlay(canvas, frame());
    expect(calls.clearRect).toHaveBeenCalledWith(0, 0, 640, 480);
    expect(calls.stroke.mock.calls.length).toBeGreaterThan(handConnections.length);
    expect(calls.fill).toHaveBeenCalledTimes(21);
    expect(calls.fillText).toHaveBeenCalledWith(
      "RIGHT 1",
      expect.any(Number),
      expect.any(Number),
    );
    expect(calls.arc).toHaveBeenCalledTimes(23);
    expect(calls.moveTo).toHaveBeenCalledWith(448, 192);
  });

  it("clears the overlay when a hand disappears and ignores unusable points", () => {
    const calls = context();
    const canvas = {
      width: 640,
      height: 480,
      dataset: {},
      getContext: () => calls,
    } as unknown as HTMLCanvasElement;
    drawHandOverlay(canvas, null);
    expect(calls.clearRect).toHaveBeenCalledOnce();
    expect(calls.beginPath).not.toHaveBeenCalled();
    const invalid = frame();
    invalid.hands[0].landmarks[0] = {
      index: 0,
      x: Number.NaN,
      y: 0.2,
      z: 0,
    };
    expect(() => drawHandOverlay(canvas, invalid)).not.toThrow();
  });
});
