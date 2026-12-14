import { useEffect, useRef, useState, type RefObject } from "react";
import {
  defaultHandTracking,
  drawHandOverlay,
  type HandFrame,
  type HandTrackingOptions,
} from "./handLandmarks";

export const modes = {
  ORIGINAL: "Original",
  GRAYSCALE: "Grayscale",
  GAUSSIAN_BLUR: "Gaussian blur",
  BINARY_THRESHOLD: "Binary threshold",
  EDGE_DETECTION: "Edge detection",
  ADAPTIVE_THRESHOLD: "Adaptive threshold",
} as const;

export type Mode = keyof typeof modes;
type Connection = "off" | "connecting" | "connected" | "retrying" | "offline";
const maxBytes = 512 * 1024;
const retries = [500, 1000, 2000];
const emptyMetrics = {
  sentFps: 0,
  processedFps: 0,
  processing: 0,
  roundTrip: 0,
  processed: 0,
  skipped: 0,
};
const emptyOverlay: RefObject<HTMLCanvasElement | null> = { current: null };

export function frameDimensions(width: number, height: number) {
  const scale = Math.min(1, 1280 / width, 720 / height);
  return {
    width: Math.max(1, Math.round(width * scale)),
    height: Math.max(1, Math.round(height * scale)),
  };
}

function validHandFrame(value: unknown): HandFrame | null {
  if (!value || typeof value !== "object") return null;
  const frame = value as Partial<HandFrame>;
  if (!Array.isArray(frame.hands) || typeof frame.status !== "string") return null;
  return frame as HandFrame;
}

export function useVision(
  enabled: boolean,
  mode: Mode,
  fps: number,
  video: RefObject<HTMLVideoElement | null>,
  output: RefObject<HTMLCanvasElement | null>,
  overlay: RefObject<HTMLCanvasElement | null> = emptyOverlay,
  handTracking: HandTrackingOptions = defaultHandTracking,
  resetVersion = 0,
) {
  const handEnabled = handTracking.enabled;
  const preferredHand = handTracking.preferredHand;
  const maxHands = handTracking.maxHands;
  const smoothingLevel = handTracking.smoothingLevel;
  const handSettings = useRef(handTracking);
  const [connection, setConnection] = useState<Connection>("off");
  const [message, setMessage] = useState("");
  const [painted, setPainted] = useState(false);
  const [handFrame, setHandFrame] = useState<HandFrame | null>(null);
  const [metrics, setMetrics] = useState(emptyMetrics);

  useEffect(() => {
    handSettings.current = {
      enabled: handEnabled,
      preferredHand,
      maxHands,
      smoothingLevel,
    };
  }, [
    handEnabled,
    preferredHand,
    maxHands,
    smoothingLevel,
  ]);

  useEffect(() => {
    if (!enabled) return;
    const source = document.createElement("canvas");
    const context = source.getContext("2d", { alpha: false });
    const target = output.current;
    const handCanvas = overlay.current;
    let current: WebSocket | null = null;
    let configured = false;
    let settingsSent: HandTrackingOptions | null = null;
    let latestFrame: HandFrame | null = null;
    let lastDiagnostics = -Infinity;
    let stopped = false;
    let nextSequence = 0;
    let attempts = 0;
    let reconnectTimer = 0;
    let deadline = 0;
    let sent = 0;
    let totalProcessed = 0;
    let skipped = 0;
    let totalProcessing = 0;
    let totalRoundTrip = 0;
    let last = { sent: 0, processed: 0, time: performance.now() };
    let pending: {
      started: number;
      sequence: number;
      serverMs?: number;
      hand?: HandFrame | null;
    } | null = null;

    function clearPending() {
      window.clearTimeout(deadline);
      pending = null;
    }

    function clearOverlay() {
      if (handCanvas) drawHandOverlay(handCanvas, null);
    }

    function paintOverlay(frame: HandFrame | null) {
      if (!handCanvas || !target) return;
      if (handCanvas.width !== target.width) handCanvas.width = target.width;
      if (handCanvas.height !== target.height) handCanvas.height = target.height;
      drawHandOverlay(handCanvas, frame);
    }

    function sendConfiguration(socket: WebSocket) {
      configured = false;
      settingsSent = handSettings.current;
      socket.send(JSON.stringify({
        type: "vision.configure",
        mode,
        fps,
        hand_tracking_enabled: settingsSent.enabled,
        preferred_hand: settingsSent.preferredHand,
        max_hands: settingsSent.maxHands,
        smoothing_level: settingsSent.smoothingLevel,
      }));
      window.clearTimeout(deadline);
      deadline = window.setTimeout(() => socket.close(), 4000);
    }

    function setup() {
      if (stopped) return;
      const candidate = new WebSocket(
        `${location.protocol === "https:" ? "wss:" : "ws:"}//${location.host}/ws/vision/frames/`,
      );
      current = candidate;
      candidate.binaryType = "arraybuffer";
      nextSequence = 0;
      configured = false;
      settingsSent = null;
      deadline = window.setTimeout(() => candidate.close(), 4000);
      candidate.onmessage = (event) => {
        if (stopped || current !== candidate) return;
        if (typeof event.data === "string") {
          let reply;
          try {
            reply = JSON.parse(event.data);
          } catch {
            candidate.close();
            return;
          }
          if (
            reply?.type === "vision.ready" &&
            reply.version === 1 &&
            !configured
          ) {
            sendConfiguration(candidate);
          } else if (
            reply?.type === "vision.configured" &&
            reply.mode === mode &&
            reply.fps === fps
          ) {
            window.clearTimeout(deadline);
            configured = true;
            setConnection("connected");
            setMessage("");
          } else if (
            reply?.type === "vision.frame_result" &&
            pending &&
            reply.sequence === pending.sequence &&
            Number.isFinite(reply.processing_ms)
          ) {
            pending.serverMs = reply.processing_ms;
            pending.hand = validHandFrame(reply.hand_tracking);
          } else if (reply?.type === "vision.error") {
            if (!pending || reply.sequence !== pending.sequence) {
              candidate.close();
            } else {
              skipped++;
              clearPending();
              setMessage(
                reply.code === "frame_timeout"
                  ? "OpenCV timed out. Reconnecting…"
                  : reply.code === "hand_tracking_initializing"
                    ? "Starting the local hand model…"
                    : reply.code === "worker_busy" && handSettings.current.enabled
                      ? "Waiting for the local vision worker…"
                      : "OpenCV skipped a frame.",
              );
            }
          } else {
            candidate.close();
          }
          return;
        }

        const receipt = pending;
        if (
          !(event.data instanceof ArrayBuffer) ||
          !receipt ||
          receipt.serverMs === undefined
        ) {
          candidate.close();
          return;
        }
        void createImageBitmap(new Blob([event.data], { type: "image/jpeg" }))
          .then((bitmap) => {
            try {
              if (
                stopped ||
                current !== candidate ||
                pending !== receipt ||
                !target
              )
                return;
              if (target.width !== bitmap.width) target.width = bitmap.width;
              if (target.height !== bitmap.height)
                target.height = bitmap.height;
              target.getContext("2d")?.drawImage(bitmap, 0, 0);
              const hand = settingsSent === handSettings.current ? receipt.hand ?? null : null;
              paintOverlay(hand);
              const now = performance.now();
              if (hand?.status !== latestFrame?.status || now - lastDiagnostics >= 250) {
                setHandFrame(hand);
                lastDiagnostics = now;
              }
              latestFrame = hand;
              totalProcessed++;
              totalProcessing += receipt.serverMs!;
              totalRoundTrip += performance.now() - receipt.started;
              attempts = 0;
              setPainted(true);
              setMessage("");
              clearPending();
            } finally {
              bitmap.close();
            }
          })
          .catch(() => {
            if (current === candidate) candidate.close();
          });
      };
      candidate.onclose = () => {
        if (stopped || current !== candidate) return;
        current = null;
        if (pending) skipped++;
        clearPending();
        configured = false;
        setPainted(false);
        setHandFrame(null);
        clearOverlay();
        const delay = retries[attempts++];
        setConnection(delay === undefined ? "offline" : "retrying");
        setMessage(
          delay === undefined
            ? "OpenCV is disconnected. Toggle processing to retry."
            : "Reconnecting to local OpenCV…",
        );
        if (delay !== undefined)
          reconnectTimer = window.setTimeout(setup, delay);
      };
    }

    queueMicrotask(() => {
      if (stopped) return;
      setConnection("connecting");
      setMetrics(emptyMetrics);
      setPainted(false);
      setHandFrame(null);
      setMessage("");
      setup();
    });

    const capture = window.setInterval(() => {
      const socket = current;
      const media = video.current;
      if (
        !configured ||
        !socket ||
        socket.readyState !== WebSocket.OPEN ||
        !media?.videoWidth ||
        !media.videoHeight ||
        !context
      )
        return;
      if (document.hidden || pending || socket.bufferedAmount > 0) {
        skipped++;
        return;
      }
      if (settingsSent !== handSettings.current) {
        clearOverlay();
        setHandFrame(null);
        latestFrame = null;
        sendConfiguration(socket);
        return;
      }
      const work = { started: performance.now(), sequence: ++nextSequence };
      pending = work;
      deadline = window.setTimeout(() => {
        setMessage("Frame response timed out. Reconnecting…");
        socket.close();
      }, 2200);
      const size = frameDimensions(media.videoWidth, media.videoHeight);
      if (source.width !== size.width) source.width = size.width;
      if (source.height !== size.height) source.height = size.height;
      context.drawImage(media, 0, 0, size.width, size.height);
      source.toBlob(
        (blob) => {
          if (
            stopped ||
            current !== socket ||
            pending !== work ||
            socket.readyState !== WebSocket.OPEN
          )
            return;
          if (!blob || blob.size > maxBytes) {
            nextSequence--;
            skipped++;
            clearPending();
            setMessage(
              "The frame exceeds the local JPEG limit. Try a lower resolution.",
            );
            return;
          }
          socket.send(blob);
          sent++;
        },
        "image/jpeg",
        0.72,
      );
    }, 1000 / fps);

    const report = window.setInterval(() => {
      const now = performance.now();
      const seconds = (now - last.time) / 1000;
      setMetrics({
        sentFps: (sent - last.sent) / seconds,
        processedFps: (totalProcessed - last.processed) / seconds,
        processing: totalProcessed ? totalProcessing / totalProcessed : 0,
        roundTrip: totalProcessed ? totalRoundTrip / totalProcessed : 0,
        processed: totalProcessed,
        skipped,
      });
      last = { sent, processed: totalProcessed, time: now };
    }, 1000);

    const close = () => {
      stopped = true;
      window.clearInterval(capture);
      window.clearInterval(report);
      window.clearTimeout(reconnectTimer);
      clearPending();
      clearOverlay();
      if (current) {
        current.onclose = null;
        current.onmessage = null;
        current.close();
        current = null;
      }
    };
    window.addEventListener("pagehide", close);
    return () => {
      window.removeEventListener("pagehide", close);
      close();
      if (target)
        target.getContext("2d")?.clearRect(0, 0, target.width, target.height);
    };
  }, [enabled, mode, fps, video, output, overlay, resetVersion]);

  return {
    connection: enabled ? connection : "off",
    message: enabled ? message : "",
    painted: enabled && painted,
    handFrame: enabled && handEnabled ? handFrame : null,
    metrics: enabled ? metrics : emptyMetrics,
  };
}
