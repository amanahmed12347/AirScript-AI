import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import {
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { MemoryRouter } from "react-router";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "@/app/App";
import { ThemeProvider } from "@/app/ThemeProvider";
import { getSystemStatus } from "@/services/api";
import type { SystemStatus } from "@/types/system";

vi.mock("@/services/api", () => ({ getSystemStatus: vi.fn() }));
const backend = vi.mocked(getSystemStatus);
const status: SystemStatus = {
  version: "0.1.0",
  phase: 1,
  execution: "local",
  backend: "available",
  mysql: "available",
  computer_vision: "unavailable",
  gesture: "not_implemented",
  cnn: "not_implemented",
  bilstm: "not_implemented",
  ocr: "not_implemented",
  qwen_file: "available",
  qwen_inference: "not_verified",
  qwen_smoke: "available",
  online_ai: "not_configured",
};

function start(path = "/") {
  const client = new QueryClient({
    defaultOptions: { queries: { gcTime: 0 } },
  });
  return render(
    <QueryClientProvider client={client}>
      <ThemeProvider>
        <MemoryRouter initialEntries={[path]}>
          <App />
        </MemoryRouter>
      </ThemeProvider>
    </QueryClientProvider>,
  );
}

beforeEach(() => {
  backend.mockReset();
  backend.mockResolvedValue(status);
});

describe("AirScript workspace", () => {
  it("renders live status and version from the response", async () => {
    start();
    expect(screen.getByRole("heading", { name: "Overview" })).toBeVisible();
    expect(await screen.findByText("Backend connected")).toBeVisible();
    expect(screen.getByText("v0.1.0")).toBeVisible();
    const card = screen
      .getByRole("heading", { name: "Qwen model file" })
      .closest("article")!;
    expect(within(card).getByText("Available")).toBeVisible();
    expect(
      within(screen.getByRole("row", { name: /Qwen runtime/ })).getByText(
        "Not verified",
      ),
    ).toBeVisible();
  });

  it("announces loading", () => {
    backend.mockReturnValue(new Promise(() => {}));
    start();
    expect(screen.getByText("Checking system services")).toBeInTheDocument();
    expect(screen.getByText("Connecting")).toBeVisible();
  });

  it("retries a failed read and shows backend failure", async () => {
    backend.mockRejectedValue(new Error("Network unavailable"));
    start();
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Django is unreachable",
    );
    expect(backend).toHaveBeenCalledTimes(2);
    backend.mockResolvedValue(status);
    fireEvent.click(screen.getByRole("button", { name: "Refresh status" }));
    expect(await screen.findByText("Backend connected")).toBeVisible();
  });

  it("reports MySQL failure while Django remains reachable", async () => {
    backend.mockResolvedValue({ ...status, mysql: "unavailable" });
    start("/diagnostics");
    expect(await screen.findByText("MySQL is unavailable")).toBeVisible();
    expect(screen.getByText("Backend connected")).toBeVisible();
  });

  it("renders planned routes via sidebar navigation", async () => {
    start();
    await screen.findByText("Backend connected");
    fireEvent.click(screen.getByRole("link", { name: "Air Writing" }));
    expect(screen.getByRole("heading", { name: "Air Writing" })).toBeVisible();
    expect(
      screen.getByText(
        "Hand tracking is Phase 4. Air handwriting and gesture recognition remain later phases.",
      ),
    ).toBeVisible();
    fireEvent.click(screen.getByRole("link", { name: "System Diagnostics" }));
    expect(
      screen.getByRole("heading", { name: "System Diagnostics" }),
    ).toBeVisible();
  });

  it("can collapse and expand navigation", async () => {
    start();
    await screen.findByText("Backend connected");
    fireEvent.click(screen.getByRole("button", { name: "Collapse sidebar" }));
    expect(
      screen.getByRole("button", { name: "Expand sidebar" }),
    ).toHaveAttribute("aria-expanded", "false");
    fireEvent.click(screen.getByRole("button", { name: "Expand sidebar" }));
    expect(
      screen.getByRole("button", { name: "Collapse sidebar" }),
    ).toHaveAttribute("aria-expanded", "true");
  });

  it("changes and persists the theme", async () => {
    start("/settings");
    await screen.findByText("Backend connected");
    fireEvent.click(screen.getByRole("button", { name: "Light" }));
    await waitFor(() =>
      expect(document.documentElement).toHaveAttribute("data-theme", "light"),
    );
    expect(localStorage.getItem("airscript-theme")).toBe("light");
    expect(screen.getByRole("button", { name: "Light" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
  });
});
