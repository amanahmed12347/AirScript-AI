import { api } from "./http";

export interface HandTrackingCapability {
  enabled: boolean;
  supported: boolean;
  mediapipe_available: boolean;
  model_present: boolean;
  model_verified: boolean;
  runtime_verified: boolean;
  inference_verified: boolean;
  max_hands: number;
  preferred_hands: string[];
  smoothing_levels: string[];
  landmark_count: number;
  landmark_schema_version: number;
}

export interface VisionCapabilities {
  opencv_available: boolean;
  processing_implemented: boolean;
  modes: string[];
  resolutions: { width: number; height: number }[];
  rates: number[];
  max_bytes: number;
  protocol_version: number;
  hand_tracking?: HandTrackingCapability;
}

export async function getVisionCapabilities(signal?: AbortSignal) {
  const result = await api.get<VisionCapabilities>("vision/capabilities/", {
    signal,
  });
  return result.data;
}
