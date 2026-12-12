import type { ServiceState } from "@/types/system";

type DisplayState = ServiceState | "checking";
const labels: Record<DisplayState, string> = {
  available: "Available",
  unavailable: "Unavailable",
  not_configured: "Not configured",
  not_implemented: "Not implemented",
  not_verified: "Not verified",
  checking: "Checking",
};

export function StatusPill({
  state,
  label,
}: {
  state: DisplayState;
  label?: string;
}) {
  return (
    <span className={`status-pill status-${state}`}>
      <span aria-hidden="true" />
      {label ?? labels[state]}
    </span>
  );
}
