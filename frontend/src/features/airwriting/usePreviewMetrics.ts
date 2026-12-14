import { useEffect, useState, type RefObject } from "react";

export function usePreviewMetrics(
  active: boolean,
  video: RefObject<HTMLVideoElement | null>,
) {
  const [metrics, setMetrics] = useState({
    width: 0,
    height: 0,
    fps: null as number | null,
  });
  useEffect(() => {
    const media = video.current;
    if (!active || !media) return;
    let callback = 0;
    let frames = 0;
    let last = performance.now();
    const hasCounter = typeof media.requestVideoFrameCallback === "function";
    function count() {
      frames++;
      callback = media!.requestVideoFrameCallback(count);
    }
    if (hasCounter) callback = media.requestVideoFrameCallback(count);
    const timer = window.setInterval(() => {
      const now = performance.now();
      setMetrics({
        width: media.videoWidth,
        height: media.videoHeight,
        fps: hasCounter ? (frames * 1_000) / (now - last) : null,
      });
      frames = 0;
      last = now;
    }, 1_000);
    return () => {
      window.clearInterval(timer);
      if (hasCounter) media.cancelVideoFrameCallback(callback);
    };
  }, [active, video]);
  return active ? metrics : { width: 0, height: 0, fps: null };
}
