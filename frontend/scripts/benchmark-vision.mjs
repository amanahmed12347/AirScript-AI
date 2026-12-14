import console from "node:console";
import process from "node:process";
import { readFile } from "node:fs/promises";
import { URL } from "node:url";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { setTimeout as delay } from "node:timers/promises";
import { chromium } from "playwright";

const baseURL = process.env.AIRSCRIPT_BASE_URL ?? "http://127.0.0.1:5174";
const hands = process.env.AIRSCRIPT_BENCHMARK_HANDS === "1";
const seconds = Number(process.env.AIRSCRIPT_BENCHMARK_SECONDS ?? (hands ? 15 : 300));
if (!Number.isFinite(seconds) || seconds < 1)
  throw new Error("Benchmark duration must be positive.");

const command = promisify(execFile);
async function serverUsage() {
  if (process.platform !== "win32") return null;
  const { stdout } = await command(
    "powershell.exe",
    [
      "-NoProfile",
      "-Command",
      "$listener=Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort 8000 -State Listen; " +
        "$p=Get-Process -Id $listener.OwningProcess; " +
        "[pscustomobject]@{cpu_seconds=$p.CPU; working_bytes=$p.WorkingSet64; peak_bytes=$p.PeakWorkingSet64; cores=[Environment]::ProcessorCount}|ConvertTo-Json -Compress",
    ],
    { windowsHide: true },
  );
  return JSON.parse(stdout);
}

const browser = await chromium.launch({
  channel: process.env.PLAYWRIGHT_CHANNEL || "chrome",
  args: [
    "--use-fake-device-for-media-stream",
    "--use-fake-ui-for-media-stream",
    "--enable-precise-memory-info",
  ],
});
try {
  const context = await browser.newContext({
    baseURL,
    permissions: ["camera"],
  });
  await context.route("**/*", (route) =>
    new URL(route.request().url()).hostname === "127.0.0.1"
      ? route.continue()
      : route.abort(),
  );
  const page = await context.newPage();
  await page.addInitScript(() => {
    const NativeSocket = globalThis.WebSocket;
    globalThis.visionRoundTrips = [];
    globalThis.WebSocket = class extends NativeSocket {
      sentAt;
      constructor(...args) {
        super(...args);
        if (!this.url.endsWith("/ws/vision/frames/")) return;
        this.addEventListener("message", (event) => {
          if (typeof event.data !== "string" && this.sentAt !== undefined) {
            globalThis.visionRoundTrips.push(globalThis.performance.now() - this.sentAt);
            this.sentAt = undefined;
          }
        });
      }
      send(data) {
        if (typeof data !== "string" && this.url.endsWith("/ws/vision/frames/"))
          this.sentAt = globalThis.performance.now();
        super.send(data);
      }
    };
  });
  if (hands) {
    const fixture = await readFile(
      new URL("../../backend/tests/fixtures/right_hands.jpg", import.meta.url),
    );
    await page.addInitScript((jpeg) => {
      const image = new globalThis.Image();
      image.src = jpeg;
      const visibility = { value: true };
      Object.assign(globalThis.window, { fixtureVisibility: visibility });
      globalThis.navigator.mediaDevices.getUserMedia = async ({ video }) => {
        await image.decode();
        const canvas = globalThis.document.createElement("canvas");
        canvas.width = video.width?.ideal ?? 640;
        canvas.height = video.height?.ideal ?? 480;
        const context = canvas.getContext("2d");
        function paint() {
          if (visibility.value) context.drawImage(image, 0, 0, canvas.width, canvas.height);
          else context.fillRect(0, 0, canvas.width, canvas.height);
        }
        paint();
        const stream = canvas.captureStream(30);
        const [track] = stream.getVideoTracks();
        const stop = track.stop.bind(track);
        const timer = globalThis.setInterval(paint, 33);
        track.stop = () => {
          globalThis.clearInterval(timer);
          stop();
        };
        return stream;
      };
    }, `data:image/jpeg;base64,${fixture.toString("base64")}`);
  }
  let accumulator;
  page.on("websocket", (socket) => {
    if (!socket.url().endsWith("/ws/vision/frames/")) return;
    socket.on("framereceived", ({ payload }) => {
      if (!accumulator || typeof payload !== "string") return;
      const data = JSON.parse(payload);
      if (data.type !== "vision.frame_result") return;
      accumulator.frames++;
      const tracking = data.hand_tracking;
      if (tracking) {
        accumulator.handCounts[tracking.hands_detected] =
          (accumulator.handCounts[tracking.hands_detected] ?? 0) + 1;
        if (Number.isFinite(tracking.inference_ms)) accumulator.inference.push(tracking.inference_ms);
        accumulator.initialization = tracking.initialization_ms;
      }
      for (const key of [
        "decode_ms",
        "transform_ms",
        "encode_ms",
        "processing_ms",
      ]) {
        accumulator[key] += data[key];
      }
      accumulator.size = [data.width, data.height];
    });
  });
  await page.goto("/air-writing");
  const output = page.getByLabel("Processed frame");
  const metrics = page.getByRole("region", { name: "Camera diagnostics" });
  const readUi = () => metrics.locator("dd").allTextContents();

  async function start(preset, mode, fps, tracking) {
    await page.getByLabel("Resolution").selectOption(String(preset));
    await page.getByLabel("Processing mode").selectOption(mode);
    await page.getByLabel("Processing rate").selectOption(String(fps));
    await page.getByRole("button", { name: "Start camera" }).click();
    await page.getByLabel("Live camera preview").waitFor({ state: "visible" });
    await page.getByRole("button", { name: "Enable processing" }).click();
    await output.waitFor({ state: "visible", timeout: 15000 });
    if (tracking) {
      await page.evaluate((visible) => { globalThis.window.fixtureVisibility.value = visible; }, tracking.visible);
      await page.getByLabel("Enable hand tracking").check();
      await page.getByLabel("Preferred hand").selectOption("AUTO");
      await page.getByLabel("Maximum hands").selectOption(String(tracking.count));
      await page.getByLabel("Landmark smoothing").selectOption(tracking.smoothing);
      await metrics.getByText(tracking.visible ? "Hand tracked" : "Searching for a hand", { exact: true })
        .waitFor({ state: "visible", timeout: 30000 });
    }
  }

  async function stop() {
    await page.getByRole("button", { name: "Stop camera" }).click();
    await output.waitFor({ state: "hidden" });
  }

  async function measure(preset, mode, fps, span, tracking) {
    await start(preset, mode, fps, tracking);
    const baseline = await serverUsage();
    const seen = [];
    accumulator = {
      frames: 0,
      decode_ms: 0,
      transform_ms: 0,
      encode_ms: 0,
      processing_ms: 0,
      size: null,
      inference: [],
      handCounts: {},
      initialization: null,
    };
    const firstUi = await readUi();
    await page.evaluate(() => { globalThis.visionRoundTrips.length = 0; });
    const begin = globalThis.performance.now();
    for (let remaining = span; remaining > 0; remaining -= 60) {
      await delay(Math.min(60, remaining) * 1000);
      if (remaining > 60) {
        seen.push(await serverUsage());
        console.log(
          JSON.stringify({
            progress_seconds: Math.round(
              (globalThis.performance.now() - begin) / 1000,
            ),
            processed: accumulator.frames,
            working_bytes: seen.at(-1)?.working_bytes,
          }),
        );
      }
    }
    const elapsed = (globalThis.performance.now() - begin) / 1000;
    const readings = accumulator;
    accumulator = null;
    const roundTrips = await page.evaluate(() => globalThis.visionRoundTrips);
    const ui = await readUi();
    const after = await serverUsage();
    seen.push(after);
    if (!readings.frames) throw new Error("No processed frames were observed.");
    const statistics = (samples) => samples.length ? {
      mean: samples.reduce((total, value) => total + value, 0) / samples.length,
      p95: [...samples].sort((a, b) => a - b)[Math.ceil(samples.length * 0.95) - 1],
    } : null;
    const result = {
      tracking,
      hands_per_frame: readings.handCounts,
      inference_ms: statistics(readings.inference),
      init_ms: readings.initialization,
      transport_round_trip_ms: statistics(roundTrips),
      mode,
      requested_fps: fps,
      actual_resolution: readings.size,
      elapsed_seconds: elapsed,
      processed: readings.frames,
      achieved_fps: readings.frames / elapsed,
      skipped: Number(ui[7]) - Number(firstUi[7]),
      preview_fps: ui[1],
      mean_decode_ms: readings.decode_ms / readings.frames,
      mean_transform_ms: readings.transform_ms / readings.frames,
      mean_encode_ms: readings.encode_ms / readings.frames,
      mean_processing_ms: readings.processing_ms / readings.frames,
      mean_round_trip: ui[5],
      backend_cpu_percent_of_host:
        baseline && after
          ? (100 * (after.cpu_seconds - baseline.cpu_seconds)) /
            (elapsed * after.cores)
          : null,
      backend_start_mib: baseline?.working_bytes / 1048576 || null,
      backend_sampled_mib: seen.map(
        (sample) => sample?.working_bytes / 1048576 || null,
      ),
      backend_peak_mib: after?.peak_bytes / 1048576 || null,
    };
    await stop();
    console.log(JSON.stringify(result));
  }

  if (hands) {
    for (const [preset, count, visible, smoothing, fps = 10] of [
      [1, 1, true, "MEDIUM"],
      [1, 2, true, "HIGH"],
      [1, 1, false, "MEDIUM"],
      [1, 1, true, "OFF"],
      [0, 1, true, "MEDIUM"],
      [2, 1, true, "MEDIUM"],
      [1, 1, true, "MEDIUM", 15],
      [0, 1, true, "MEDIUM", 5],
    ]) {
      await measure(preset, "ORIGINAL", fps, seconds, { count, visible, smoothing });
    }
  } else {
    for (const [preset, mode] of [
      [0, "GAUSSIAN_BLUR"],
      [1, "GRAYSCALE"],
      [2, "EDGE_DETECTION"],
    ]) {
      await measure(preset, mode, 15, 8);
    }
    await measure(1, "GRAYSCALE", 10, seconds);
  }
  const restartMemory = [];
  for (let i = 0; i < 5; i++) {
    await start(1, "GRAYSCALE", 10, hands ? { count: 1, visible: true, smoothing: "MEDIUM" } : undefined);
    await stop();
    restartMemory.push({
      backend_mib: (await serverUsage())?.working_bytes / 1048576 || null,
      browser_js_heap_mib: await page.evaluate(
        () => globalThis.performance.memory?.usedJSHeapSize / 1048576 || null,
      ),
    });
  }
  console.log(JSON.stringify({ restart_memory: restartMemory }));
} finally {
  await browser.close();
}
