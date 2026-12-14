import { mkdir } from "node:fs/promises";
import { expect, test, type Page } from "@playwright/test";

const statusPath = "**/api/v1/system/status/";
const folder = "../docs/phase-1/screenshots";

async function capture(page: Page, name: string) {
  if (!process.env.AIRSCRIPT_CAPTURE) return;
  await mkdir(folder, { recursive: true });
  await page.screenshot({
    path: `${folder}/${name}.png`,
    fullPage: true,
    animations: "disabled",
  });
}

test("live dashboard, WebSocket proxy and Swagger use loopback only", async ({
  page,
  context,
}) => {
  const external: string[] = [];
  await context.route("**/*", async (route) => {
    const host = new URL(route.request().url()).hostname;
    if (host !== "127.0.0.1") {
      external.push(host);
      await route.abort();
      return;
    }
    await route.continue();
  });
  await page.goto("/");
  await expect(page.getByText("Backend connected")).toBeVisible();
  await expect(page.getByText("v0.4.0")).toBeVisible();
  await page.evaluate(() => {
    Object.defineProperty(navigator, "onLine", {
      configurable: true,
      value: false,
    });
    window.dispatchEvent(new Event("offline"));
  });
  const [refresh] = await Promise.all([
    page.waitForResponse(statusPath, { timeout: 5000 }),
    page.getByRole("button", { name: "Refresh status" }).click(),
  ]);
  expect(refresh.status()).toBe(200);
  const mysql = page
    .getByRole("article")
    .filter({ has: page.getByRole("heading", { name: "MySQL database" }) });
  await expect(mysql.getByText("Available", { exact: true })).toBeVisible();
  await capture(page, "desktop-dark");

  const handshake = await page.evaluate(
    () =>
      new Promise<{ payload: unknown; closeCode: number }>(
        (resolve, reject) => {
          const socket = new WebSocket(
            "ws://" + location.host + "/ws/system/status/",
          );
          let payload: unknown;
          socket.onmessage = (event) => {
            payload = JSON.parse(event.data);
          };
          socket.onerror = () =>
            reject(new Error("WebSocket connection failed"));
          socket.onclose = (event) =>
            resolve({ payload, closeCode: event.code });
        },
      ),
  );
  expect(handshake).toEqual({
    payload: { type: "system.status", backend: "available", version: "0.4.0" },
    closeCode: 1000,
  });

  await page.getByRole("button", { name: "Use light theme" }).click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await capture(page, "desktop-light");
  await page.getByRole("link", { name: "View API docs" }).click();
  await expect(
    page
      .locator(".swagger-ui")
      .getByText("AirScript AI API", { exact: false })
      .first(),
  ).toBeVisible();
  await expect(
    page.locator(".swagger-ui").getByText("/api/v1/health/live/"),
  ).toBeVisible();
  expect(external).toEqual([]);
});

test("small laptop and narrow navigation", async ({ page }) => {
  await page.setViewportSize({ width: 1024, height: 768 });
  await page.goto("/");
  await expect(page.getByText("Backend connected")).toBeVisible();
  await capture(page, "laptop-dark");
  await page.setViewportSize({ width: 390, height: 844 });
  const nav = page.getByRole("navigation", { name: "Workspace navigation" });
  await expect(nav).toBeHidden();
  await capture(page, "narrow-dark");
  await page.getByRole("button", { name: "Open navigation" }).click();
  await nav.getByRole("link", { name: "System Diagnostics" }).click();
  await expect(
    page.getByRole("heading", { name: "System Diagnostics" }),
  ).toBeVisible();
  await expect(nav).toBeHidden();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(
    390,
  );
});

test("loading and backend unavailable rendering", async ({ page }) => {
  let releaseRequest!: () => void;
  const firstRequest = new Promise<void>((resolve) => {
    releaseRequest = resolve;
  });
  await page.route(statusPath, async (route) => {
    await firstRequest;
    await route.fulfill({ status: 502, body: "Backend unavailable" });
  });
  await page.goto("/");
  await expect(page.getByText("Connecting", { exact: true })).toBeVisible();
  await capture(page, "loading");
  releaseRequest();
  await expect(page.getByRole("alert")).toContainText("Django is unreachable");
  await capture(page, "backend-unavailable");
});
