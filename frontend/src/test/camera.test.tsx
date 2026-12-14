import { act, renderHook, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { resolutions, useCamera } from "@/features/airwriting/useCamera";
import { frameDimensions } from "@/features/airwriting/useVision";

const getUserMedia = vi.fn();
const enumerateDevices = vi.fn();
const descriptor = Object.getOwnPropertyDescriptor(navigator, "mediaDevices");

function media() {
  const track = Object.assign(new EventTarget(), {
    stop: vi.fn(),
    readyState: "live",
  });
  return {
    stream: {
      getTracks: () => [track],
      getVideoTracks: () => [track],
    } as unknown as MediaStream,
    track,
  };
}

function initialize() {
  const hook = renderHook(() => useCamera());
  const video = hook.result.current[0];
  video.current = document.createElement("video");
  return { ...hook, video };
}

beforeEach(() => {
  vi.stubGlobal("isSecureContext", true);
  getUserMedia.mockReset();
  enumerateDevices.mockReset().mockResolvedValue([]);
  Object.defineProperty(navigator, "mediaDevices", {
    configurable: true,
    value: { getUserMedia, enumerateDevices },
  });
  vi.spyOn(HTMLMediaElement.prototype, "play").mockResolvedValue();
});

afterEach(() => {
  if (descriptor) Object.defineProperty(navigator, "mediaDevices", descriptor);
  else Reflect.deleteProperty(navigator, "mediaDevices");
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("explicit camera lifetime", () => {
  it("opens only video after Start, applies selected settings, and releases replaced streams", async () => {
    const first = media();
    const second = media();
    getUserMedia
      .mockResolvedValueOnce(first.stream)
      .mockResolvedValueOnce(second.stream);
    enumerateDevices.mockResolvedValue([
      { kind: "videoinput", deviceId: "local", label: "Test camera" },
    ]);
    const { result, video, unmount } = initialize();
    expect(result.current[1].state).toBe("idle");
    expect(getUserMedia).not.toHaveBeenCalled();
    await act(() => result.current[1].start("", resolutions[1], "front"));
    expect(result.current[1].state).toBe("active");
    expect(video.current?.srcObject).toBe(first.stream);
    expect(getUserMedia).toHaveBeenNthCalledWith(1, {
      audio: false,
      video: {
        width: { ideal: 640 },
        height: { ideal: 480 },
        facingMode: { ideal: "user" },
      },
    });
    await waitFor(() => expect(result.current[1].devices).toHaveLength(1));
    await act(() => result.current[1].start("local", resolutions[0], "system"));
    expect(first.track.stop).toHaveBeenCalledOnce();
    expect(getUserMedia).toHaveBeenNthCalledWith(2, {
      audio: false,
      video: {
        width: { ideal: 320 },
        height: { ideal: 240 },
        deviceId: { exact: "local" },
      },
    });
    unmount();
    expect(second.track.stop).toHaveBeenCalledOnce();
  });

  it("closes a stream that arrives after Stop", async () => {
    const late = media();
    let resolve!: (stream: MediaStream) => void;
    getUserMedia.mockReturnValue(
      new Promise<MediaStream>((done) => {
        resolve = done;
      }),
    );
    const { result, video } = initialize();
    let opening!: Promise<void>;
    act(() => {
      opening = result.current[1].start("", resolutions[1], "system");
    });
    expect(result.current[1].state).toBe("requesting");
    act(() => result.current[1].stop());
    expect(result.current[1].state).toBe("idle");
    await act(async () => {
      resolve(late.stream);
      await opening;
    });
    expect(late.track.stop).toHaveBeenCalledOnce();
    expect(video.current?.srcObject).toBeNull();
  });

  it.each([
    ["NotAllowedError", "denied or dismissed"],
    ["NotFoundError", "No matching camera"],
    ["NotReadableError", "could not start"],
    ["OverconstrainedError", "does not support"],
  ])("shows %s without automatically retrying", async (name, message) => {
    getUserMedia.mockRejectedValue(
      new DOMException("private browser detail", name),
    );
    const { result } = initialize();
    await act(() => result.current[1].start("", resolutions[1], "system"));
    expect(result.current[1].state).toBe("error");
    expect(result.current[1].error).toContain(message);
    expect(getUserMedia).toHaveBeenCalledTimes(1);
  });

  it("surfaces playback failure and releases the acquired track", async () => {
    const failed = media();
    getUserMedia.mockResolvedValue(failed.stream);
    vi.mocked(HTMLMediaElement.prototype.play).mockRejectedValue(
      new Error("device failed"),
    );
    const { result } = initialize();
    await act(() => result.current[1].start("", resolutions[1], "system"));
    expect(result.current[1].state).toBe("error");
    expect(failed.track.stop).toHaveBeenCalledOnce();
  });

  it("handles device removal and leaves camera off", async () => {
    const input = media();
    getUserMedia.mockResolvedValue(input.stream);
    const { result } = initialize();
    await act(() => result.current[1].start("", resolutions[1], "system"));
    act(() => input.track.dispatchEvent(new Event("ended")));
    expect(result.current[1].error).toContain("disconnected");
    expect(input.track.stop).toHaveBeenCalledOnce();
  });

  it("preserves geometry while reducing high-resolution or portrait frames", () => {
    expect(frameDimensions(640, 480)).toEqual({ width: 640, height: 480 });
    expect(frameDimensions(1920, 1080)).toEqual({ width: 1280, height: 720 });
    expect(frameDimensions(1080, 1920)).toEqual({ width: 405, height: 720 });
  });
});
