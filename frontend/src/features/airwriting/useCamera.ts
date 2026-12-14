import { useCallback, useEffect, useRef, useState } from "react";

export type CameraState =
  "idle" | "requesting" | "starting" | "active" | "stopping" | "error";
export type Facing = "front" | "rear" | "system";
export const resolutions = [
  { label: "320 × 240", width: 320, height: 240 },
  { label: "640 × 480", width: 640, height: 480 },
  { label: "1280 × 720", width: 1280, height: 720 },
] as const;

export function cameraError(error: unknown) {
  const name =
    error &&
    typeof error === "object" &&
    "name" in error &&
    typeof error.name === "string"
      ? error.name
      : "";
  switch (name) {
    case "NotAllowedError":
    case "PermissionDeniedError":
      return "Camera permission was denied or dismissed. Allow camera access in your browser and try again.";
    case "NotFoundError":
      return "No matching camera was found. Connect one or choose a different camera.";
    case "NotReadableError":
    case "AbortError":
      return "The camera could not start. Close other apps using it and try again.";
    case "OverconstrainedError":
      return "This camera does not support the selected settings. Choose another preset or camera.";
    case "SecurityError":
      return "Camera access is unavailable in this browser context. Open AirScript on localhost.";
    default:
      return "The camera could not initialize. Try starting it again.";
  }
}

export function useCamera() {
  const video = useRef<HTMLVideoElement>(null);
  const stream = useRef<MediaStream | null>(null);
  const generation = useRef(0);
  const [state, setState] = useState<CameraState>("idle");
  const [error, setError] = useState("");
  const [devices, setDevices] = useState<MediaDeviceInfo[]>([]);

  const refresh = useCallback(async () => {
    const request = generation.current;
    try {
      const inputs = await navigator.mediaDevices?.enumerateDevices();
      if (request === generation.current && inputs) {
        setDevices(
          inputs.filter(
            (device) => device.kind === "videoinput" && device.deviceId,
          ),
        );
      }
    } catch {
      // Device enumeration can fail before permission. The default camera still works.
    }
  }, []);

  const release = useCallback(() => {
    generation.current++;
    stream.current?.getTracks().forEach((track) => track.stop());
    stream.current = null;
    if (video.current) video.current.srcObject = null;
  }, []);

  const stop = useCallback(() => {
    setState("stopping");
    release();
    setError("");
    setState("idle");
  }, [release]);

  useEffect(() => {
    let mounted = true;
    queueMicrotask(() => {
      if (mounted) void refresh();
    });
    navigator.mediaDevices?.addEventListener?.("devicechange", refresh);
    window.addEventListener("pagehide", stop);
    return () => {
      mounted = false;
      navigator.mediaDevices?.removeEventListener?.("devicechange", refresh);
      window.removeEventListener("pagehide", stop);
      release();
    };
  }, [refresh, release, stop]);

  async function start(
    deviceId: string,
    preset: (typeof resolutions)[number],
    facing: Facing,
  ) {
    release();
    const request = generation.current;
    setError("");
    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) {
      setError(
        !window.isSecureContext
          ? "Camera access requires a secure context. Open AirScript on localhost."
          : "This browser does not provide camera access.",
      );
      setState("error");
      return;
    }
    setState("requesting");
    const selection = deviceId
      ? { deviceId: { exact: deviceId } }
      : facing !== "system"
        ? { facingMode: { ideal: facing === "rear" ? "environment" : "user" } }
        : {};
    try {
      const media = await navigator.mediaDevices.getUserMedia({
        audio: false,
        video: {
          width: { ideal: preset.width },
          height: { ideal: preset.height },
          ...selection,
        },
      });
      if (request !== generation.current || !video.current) {
        media.getTracks().forEach((track) => track.stop());
        return;
      }
      stream.current = media;
      const track = media.getVideoTracks()[0];
      if (!track || track.readyState === "ended")
        throw new Error("Missing active video track");
      track.addEventListener(
        "ended",
        () => {
          if (request !== generation.current) return;
          release();
          setError("The camera disconnected. Select a camera and start again.");
          setState("error");
        },
        { once: true },
      );
      setState("starting");
      video.current.srcObject = media;
      await video.current.play();
      if (request !== generation.current) return;
      setState("active");
      void refresh();
    } catch (failure) {
      if (request !== generation.current) return;
      release();
      setError(cameraError(failure));
      setState("error");
    }
  }

  return [video, { state, error, devices, start, stop }] as const;
}
