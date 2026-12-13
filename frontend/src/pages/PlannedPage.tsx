import { Link } from "react-router";
import { ArrowLeft, Settings } from "lucide-react";
import { useTheme } from "@/app/theme";
import { Button } from "@/components/ui/button";
import { SessionPanel } from "./SessionPanel";
import { WorkspacePreferencesPanel } from "./WorkspacePreferences";
import type { routes } from "@/app/routes";

export function PlannedPage({ route }: { route: (typeof routes)[number] }) {
  const Icon = route.icon;
  return (
    <>
      <div className="page-heading">
        <h1>{route.label}</h1>
        <p>{"summary" in route ? route.summary : ""}</p>
      </div>
      <section className="panel planned">
        <span className="service-icon">
          <Icon size={22} />
        </span>
        <h2>
          Planned for{" "}
          {route.phase ? route.phase.toLowerCase() : "a later phase"}
        </h2>
        <p>
          This workspace becomes available when its scheduled phase is
          implemented.
        </p>
        <Link to="/" className="text-link">
          <ArrowLeft size={15} /> Back to overview
        </Link>
      </section>
      {route.path === "/air-writing" && <SessionPanel />}
    </>
  );
}

export function SettingsPage() {
  const { theme, setTheme } = useTheme();
  return (
    <>
      <div className="page-heading">
        <h1>Settings</h1>
        <p>Manage preferences for this workspace.</p>
      </div>
      <section className="panel preferences">
        <div className="panel-heading">
          <span className="service-icon">
            <Settings size={18} />
          </span>
          <div>
            <h2>Appearance</h2>
            <p>Theme settings apply to this browser.</p>
          </div>
        </div>
        <div className="button-group">
          <Button
            variant={theme === "dark" ? "default" : "outline"}
            aria-pressed={theme === "dark"}
            onClick={() => setTheme("dark")}
          >
            Dark
          </Button>
          <Button
            variant={theme === "light" ? "default" : "outline"}
            aria-pressed={theme === "light"}
            onClick={() => setTheme("light")}
          >
            Light
          </Button>
        </div>
      </section>
      <WorkspacePreferencesPanel />
    </>
  );
}
