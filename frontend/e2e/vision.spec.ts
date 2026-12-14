import { mkdir } from "node:fs/promises";
import { expect, test, type Page } from "@playwright/test";

test.use({
  permissions: ["camera"],
  launchOptions: {
    args: [
      "--use-fake-device-for-media-stream",
      "--use-fake-ui-for-media-stream",
    ],
  },
});

async function start(page: Page) {
  await page.goto("/air-writing");
  const video = page.getByLabel("Live camera preview");
  await expect(video).toBeHidden();
  expect(
    await video.evaluate((element: HTMLVideoElement) => element.srcObject),
  ).toBeNull();
  await page.getByRole("button", { name: "Start camera" }).click();
  await expect(video).toBeVisible();
  await expect
    .poll(() =>
      video.evaluate((element: HTMLVideoElement) => element.videoWidth),
    )
    .toBeGreaterThan(0);
  return video;
}

test("fake webcam, real local OpenCV and offline browser controls", async ({
  page,
  context,
}) => {
  const external: string[] = [];
  await context.route("**/*", async (request) => {
    if (new URL(request.request().url()).hostname !== "127.0.0.1") {
      external.push(request.request().url());
      await request.abort();
    } else {
      await request.continue();
    }
  });
  const video = await start(page);
  const cameraPicker = page.getByLabel("Camera", { exact: true });
  await expect
    .poll(() => cameraPicker.locator("option").count())
    .toBeGreaterThan(1);
  await cameraPicker.selectOption({ index: 1 });
  await expect(video).toBeVisible();
  await page.getByLabel("Resolution").selectOption("0");
  await expect
    .poll(() =>
      video.evaluate((element: HTMLVideoElement) => element.videoWidth),
    )
    .toBe(320);
  await expect(video).toHaveClass("vision-mirrored");
  await page.getByLabel("Mirror preview").uncheck();
  await expect(video).not.toHaveClass("vision-mirrored");

  await page.evaluate(() => {
    Object.defineProperty(navigator, "onLine", {
      configurable: true,
      value: false,
    });
    window.dispatchEvent(new Event("offline"));
  });
  await page.getByRole("button", { name: "Enable processing" }).click();
  const canvas = page.getByLabel("Processed frame");
  await expect(canvas).toBeVisible();
  await page.getByLabel("Processing mode").selectOption("GRAYSCALE");
  await expect
    .poll(() =>
      canvas.evaluate((element: HTMLCanvasElement) => {
        const pixel = element
          .getContext("2d")!
          .getImageData(element.width / 2, element.height / 2, 1, 1).data;
        return (
          pixel[3] === 255 && pixel[0] === pixel[1] && pixel[1] === pixel[2]
        );
      }),
    )
    .toBe(true);
  const diagnostics = page.getByRole("region", { name: "Camera diagnostics" });
  await expect(diagnostics.getByText("Mean round-trip")).toBeVisible();
  await expect(diagnostics.locator("dd").nth(5)).toContainText("ms");
  if (process.env.AIRSCRIPT_CAPTURE_VISION) {
    await mkdir("../docs/phase-3/screenshots", { recursive: true });
    await page.screenshot({
      path: "../docs/phase-3/screenshots/synthetic-camera.png",
      fullPage: true,
    });
  }

  await video.evaluate((element: HTMLVideoElement) => {
    Object.assign(window, {
      originalTrack: (element.srcObject as MediaStream).getVideoTracks()[0],
    });
  });
  await page.getByRole("button", { name: "Stop camera" }).click();
  const trackState = () =>
    page.evaluate(
      () =>
        (window as unknown as { originalTrack: MediaStreamTrack }).originalTrack
          .readyState,
    );
  await expect.poll(trackState).toBe("ended");
  await expect(canvas).toBeHidden();
  await page.getByRole("button", { name: "Start camera" }).click();
  await expect(video).toBeVisible();
  await video.evaluate((element: HTMLVideoElement) => {
    Object.assign(window, {
      originalTrack: (element.srcObject as MediaStream).getVideoTracks()[0],
    });
  });
  await page.getByRole("link", { name: "Overview", exact: true }).click();
  await expect.poll(trackState).toBe("ended");
  await page.getByRole("link", { name: "Air Writing" }).click();
  await expect(
    page.getByRole("button", { name: "Start camera" }),
  ).toBeVisible();
  await expect(
    page.getByRole("region", { name: "Writing sessions" }),
  ).toBeVisible();
  expect(external).toEqual([]);
});

test("one frame in flight, timeout and bounded reconnect", async ({ page }) => {
  let connections = 0;
  let incoming = 0;
  await page.routeWebSocket(/\/ws\/vision\/frames\/$/, (socket) => {
    connections++;
    if (connections > 1) {
      socket.connectToServer();
      return;
    }
    socket.send(JSON.stringify({ type: "vision.ready", version: 1 }));
    socket.onMessage((message) => {
      if (typeof message === "string") {
        const { mode, fps } = JSON.parse(message);
        socket.send(JSON.stringify({ type: "vision.configured", mode, fps }));
      } else {
        incoming++;
      }
    });
  });
  const video = await start(page);
  await page.getByRole("button", { name: "Enable processing" }).click();
  await expect.poll(() => incoming).toBe(1);
  await expect.poll(() => connections, { timeout: 8000 }).toBe(2);
  expect(incoming).toBe(1);
  await expect(video).toBeVisible();
  await expect(page.getByLabel("Processed frame")).toBeVisible();
});

test("an unavailable backend leaves the webcam preview running", async ({
  page,
}) => {
  await page.routeWebSocket(/\/ws\/vision\/frames\/$/, (socket) =>
    socket.close({ code: 1011 }),
  );
  const video = await start(page);
  await page.getByRole("button", { name: "Enable processing" }).click();
  await expect(
    page.getByText("OpenCV is disconnected. Toggle processing to retry."),
  ).toBeVisible({ timeout: 9000 });
  await expect(video).toBeVisible();
  await expect(page.getByLabel("Processed frame")).toBeHidden();
});

test("Daphne transport closes an oversized vision message", async ({
  page,
}) => {
  await page.goto("/");
  const rejected = await page.evaluate(
    () =>
      new Promise<boolean>((resolve) => {
        const socket = new WebSocket(`ws://${location.host}/ws/vision/frames/`);
        let ready = false;
        socket.onmessage = (event) => {
          if (JSON.parse(event.data).type === "vision.ready") {
            ready = true;
            socket.send(new ArrayBuffer(512 * 1024 + 1));
          }
        };
        socket.onclose = (event) =>
          resolve(ready && [1006, 1009].includes(event.code));
      }),
  );
  expect(rejected).toBe(true);
});
