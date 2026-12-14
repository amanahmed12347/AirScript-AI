export type ServiceState =
  | "available"
  | "unavailable"
  | "not_configured"
  | "not_implemented"
  | "not_verified";

export interface SystemStatus {
  version: string;
  phase: number;
  execution: "local" | "server";
  backend: ServiceState;
  mysql: ServiceState;
  computer_vision: ServiceState;
  opencv?: ServiceState;
  camera_processing?: ServiceState;
  mediapipe?: ServiceState;
  gesture: ServiceState;
  cnn: ServiceState;
  bilstm: ServiceState;
  ocr: ServiceState;
  qwen_file: ServiceState;
  qwen_inference: ServiceState;
  qwen_smoke: ServiceState;
  online_ai: ServiceState;
}
