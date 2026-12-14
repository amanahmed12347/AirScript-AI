import { Link, Route, Routes } from "react-router";
import { routes } from "./routes";
import { Shell } from "@/layouts/Shell";
import { StatusPage } from "@/pages/StatusPage";
import { AirWritingPage } from "@/pages/AirWritingPage";
import { PlannedPage, SettingsPage } from "@/pages/PlannedPage";

export function App() {
  return (
    <Routes>
      <Route element={<Shell />}>
        <Route index element={<StatusPage />} />
        <Route path="diagnostics" element={<StatusPage diagnostics />} />
        <Route path="air-writing" element={<AirWritingPage />} />
        <Route path="settings" element={<SettingsPage />} />
        {routes
          .filter((route) => "phase" in route && route.path !== "/air-writing")
          .map((route) => (
            <Route
              key={route.path}
              path={route.path}
              element={<PlannedPage route={route} />}
            />
          ))}
        <Route
          path="*"
          element={
            <section>
              <h1>Page unavailable</h1>
              <Link to="/">Return to overview</Link>
            </section>
          }
        />
      </Route>
    </Routes>
  );
}
