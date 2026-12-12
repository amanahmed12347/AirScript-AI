import { useState } from "react";
import {
  Activity,
  ChevronRight,
  Menu,
  Moon,
  PanelLeftClose,
  PanelLeftOpen,
  Sun,
  X,
} from "lucide-react";
import { Link, NavLink, Outlet, useLocation } from "react-router";
import { groups, routes } from "@/app/routes";
import { useTheme } from "@/app/theme";
import { StatusPill } from "@/components/StatusPill";
import { Button } from "@/components/ui/button";
import { useSystemStatus } from "@/hooks/useSystemStatus";

export function Shell() {
  const [collapsed, setCollapsed] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const { theme, setTheme } = useTheme();
  const location = useLocation();
  const current = routes.find((route) => route.path === location.pathname);
  const query = useSystemStatus();
  const disconnected = query.isError || !query.data;

  return (
    <div className={`shell${collapsed ? " collapsed" : ""}`}>
      <a className="skip" href="#main">
        Skip to content
      </a>
      <aside
        className={`sidebar${menuOpen ? " menu-open" : ""}`}
        id="workspace-sidebar"
      >
        <Link
          to="/"
          className="brand"
          aria-label="AirScript AI overview"
          onClick={() => setMenuOpen(false)}
        >
          <span className="brand-mark">
            <Activity size={20} />
          </span>
          <span className="brand-copy">
            AirScript AI<small>Local workspace</small>
          </span>
        </Link>
        <nav aria-label="Workspace navigation">
          {groups.map((group) => (
            <div className="nav-group" key={group.label}>
              <p>{group.label}</p>
              {group.items.map(({ path, label, icon: Icon }) => (
                <NavLink
                  key={path}
                  end
                  to={path}
                  title={label}
                  aria-label={label}
                  onClick={() => setMenuOpen(false)}
                >
                  <Icon size={17} aria-hidden="true" />
                  <span>{label}</span>
                </NavLink>
              ))}
            </div>
          ))}
        </nav>
        <div className="sidebar-footer">
          <span className="footer-dot" /> <span>Offline-first workspace</span>
        </div>
      </aside>
      <div className="workspace">
        <header className="topbar">
          <div className="topbar-start">
            <Button
              size="icon"
              variant="ghost"
              className="desktop-toggle"
              title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
              aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
              aria-controls="workspace-sidebar"
              aria-expanded={!collapsed}
              onClick={() => setCollapsed(!collapsed)}
            >
              {collapsed ? (
                <PanelLeftOpen size={17} />
              ) : (
                <PanelLeftClose size={17} />
              )}
            </Button>
            <Button
              size="icon"
              variant="ghost"
              className="mobile-toggle"
              aria-label={menuOpen ? "Close navigation" : "Open navigation"}
              aria-controls="workspace-sidebar"
              aria-expanded={menuOpen}
              onClick={() => setMenuOpen(!menuOpen)}
            >
              {menuOpen ? <X size={19} /> : <Menu size={19} />}
            </Button>
            <nav aria-label="Breadcrumb" className="breadcrumb">
              <span>Workspace</span>
              <ChevronRight size={13} aria-hidden="true" />
              <b aria-current="page">{current?.label ?? "Unavailable"}</b>
            </nav>
          </div>
          <div className="topbar-end">
            <div aria-live="polite">
              <StatusPill
                state={
                  query.isPending
                    ? "checking"
                    : disconnected
                      ? "unavailable"
                      : "available"
                }
                label={
                  query.isPending
                    ? "Connecting"
                    : disconnected
                      ? "Backend offline"
                      : "Backend connected"
                }
              />
            </div>
            <Button
              variant="outline"
              size="icon"
              title="Switch theme"
              aria-label={
                theme === "dark" ? "Use light theme" : "Use dark theme"
              }
              onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
            >
              {theme === "dark" ? <Sun size={17} /> : <Moon size={17} />}
            </Button>
          </div>
        </header>
        <main id="main" tabIndex={-1}>
          <Outlet />
        </main>
      </div>
    </div>
  );
}
