import { expect, test } from "@playwright/test";

const preferencesPath = "/api/v1/preferences/";

test("local session metadata and preferences persist through the React workspace", async ({
  page,
  context,
}) => {
  const starting = await page.request.get(preferencesPath);
  expect(starting.ok()).toBe(true);
  const initial = (await starting.json()) as {
    preferred_hand: "left" | "right";
  };
  const other = initial.preferred_hand === "left" ? "right" : "left";
  let changed = false;
  try {
    await page.goto("/settings");
    const handedness = page.getByLabel("Preferred hand");
    await expect(handedness).toHaveValue(initial.preferred_hand);
    await page.evaluate(() => {
      Object.defineProperty(navigator, "onLine", {
        configurable: true,
        value: false,
      });
      window.dispatchEvent(new Event("offline"));
    });
    await handedness.selectOption(other);
    const [response] = await Promise.all([
      page.waitForResponse(
        (response) =>
          response.request().method() === "PATCH" &&
          new URL(response.url()).pathname === preferencesPath,
      ),
      page.getByRole("button", { name: "Save preferences" }).click(),
    ]);
    changed = response.ok();
    expect(response.status()).toBe(200);
    await expect(page.getByText("Preferences saved.")).toBeVisible();
    await page.reload();
    await expect(handedness).toHaveValue(other);

    const actualSessions = await page.request.get("/api/v1/sessions/");
    expect(actualSessions.ok()).toBe(true);
    const data = (await actualSessions.json()) as {
      results: { title: string }[];
    };
    await page.getByRole("link", { name: "Air Writing" }).click();
    const panel = page.getByRole("region", { name: "Writing sessions" });
    if (data.results.length) {
      await expect(
        panel
          .getByRole("rowheader", { name: data.results[0].title, exact: true })
          .first(),
      ).toBeVisible();
    } else {
      await expect(panel.getByText("No writing sessions saved.")).toBeVisible();
    }
    await expect(page.getByText("Hand tracking is Phase 4. Air handwriting and gesture recognition remain later phases.")).toBeVisible();
  } finally {
    if (changed) {
      const token = (await context.cookies()).find(
        (cookie) => cookie.name === "csrftoken",
      );
      expect(token).toBeDefined();
      const restored = await page.request.patch(preferencesPath, {
        headers: {
          "X-CSRFToken": token!.value,
          Origin: new URL(page.url()).origin,
        },
        data: { preferred_hand: initial.preferred_hand },
      });
      expect(restored.ok()).toBe(true);
    }
  }
});

test("settings reports a database outage and offers retry", async ({
  page,
}) => {
  await page.route("**/api/v1/preferences/", (route) =>
    route.fulfill({
      status: 503,
      json: { detail: "Workspace storage is unavailable." },
    }),
  );
  await page.goto("/settings");
  await expect(
    page
      .getByRole("alert")
      .filter({ hasText: "MySQL storage is unavailable." }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Retry", exact: true }),
  ).toBeVisible();
});
