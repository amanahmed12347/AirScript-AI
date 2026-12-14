import {
  Activity,
  AlertCircle,
  ArrowUpRight,
  Braces,
  Cpu,
  Database,
  Layers3,
  Monitor,
  RefreshCw,
  Server,
  Workflow,
} from "lucide-react";
import { Link } from "react-router";
import { StatusPill } from "@/components/StatusPill";
import { Button } from "@/components/ui/button";
import { useSystemStatus } from "@/hooks/useSystemStatus";
import type { ServiceState, SystemStatus } from "@/types/system";

const essentials = [
  {
    key: "backend",
    name: "Django backend",
    detail: "REST and ASGI",
    icon: Server,
  },
  {
    key: "mysql",
    name: "MySQL database",
    detail: "Application storage",
    icon: Database,
  },
  {
    key: "qwen_file",
    name: "Qwen model file",
    detail: "Local GGUF checkpoint",
    icon: Cpu,
  },
] as const;

const services = [
  { key: "backend", name: "Django backend", detail: "REST API and ASGI" },
  { key: "mysql", name: "MySQL database", detail: "Readiness probe" },
  { key: "computer_vision", name: "OpenCV", detail: "Local image operations" },
  {
    key: "camera_processing",
    name: "Camera processing",
    detail: "Loopback vision pipeline",
  },
  {
    key: "mediapipe",
    name: "MediaPipe",
    detail: "Hand Landmarker runtime",
  },
  {
    key: "hand_tracking",
    name: "Hand tracking",
    detail: "21-point landmark inference",
  },
  {
    key: "hand_tracking_model",
    name: "Hand model",
    detail: "Pinned local task asset",
  },
  {
    key: "hand_tracking_inference",
    name: "Hand inference",
    detail: "Real model verification",
  },
  { key: "gesture", name: "Gesture recognition", detail: "Custom classifier" },
  { key: "cnn", name: "Character recognition", detail: "CNN character model" },
  {
    key: "bilstm",
    name: "Trajectory recognition",
    detail: "BiLSTM sequence model",
  },
  {
    key: "ocr",
    name: "Optical character recognition",
    detail: "Image-to-text pipeline",
  },
  {
    key: "qwen_file",
    name: "Qwen model file",
    detail: "Qwen2.5-1.5B-Instruct / Q4_K_M",
  },
  {
    key: "qwen_inference",
    name: "Qwen runtime",
    detail: "Application inference",
  },
  {
    key: "qwen_smoke",
    name: "Qwen CPU smoke test",
    detail: "Isolated synthetic completion",
  },
  {
    key: "online_ai",
    name: "Online AI providers",
    detail: "External text correction",
  },
] as const;

type ServiceKey = (typeof services)[number]["key"];
type Source = (key: ServiceKey) => ServiceState | "checking";

function WorkspaceDetails({ data }: { data?: SystemStatus }) {
  return (
    <section className="panel details">
      <div className="panel-heading">
        <span className="service-icon">
          <Layers3 size={18} />
        </span>
        <div>
          <h2>Workspace details</h2>
          <p>Runtime and release information.</p>
        </div>
      </div>
      <dl>
        <div>
          <dt>Project version</dt>
          <dd>{data ? `v${data.version}` : "—"}</dd>
        </div>
        <div>
          <dt>Current phase</dt>
          <dd>{data ? `Phase ${data.phase}` : "—"}</dd>
        </div>
        <div>
          <dt>Execution</dt>
          <dd>
            {data?.execution === "local"
              ? "Local"
              : data?.execution === "server"
                ? "Server"
                : "—"}
          </dd>
        </div>
      </dl>
      <div className="details-footer">
        <Monitor size={16} /> Workspace runs on this device in local mode.
      </div>
    </section>
  );
}

export function StatusPage({ diagnostics = false }: { diagnostics?: boolean }) {
  const query = useSystemStatus();
  const data = query.isError ? undefined : query.data;
  const state: Source = (key) =>
    data?.[key] ??
    (query.isPending
      ? "checking"
      : key === "backend"
        ? "unavailable"
        : "not_verified");
  const rows = diagnostics
    ? services
    : services.filter(({ key }) =>
        [
          "computer_vision",
          "mediapipe",
          "hand_tracking",
          "hand_tracking_model",
          "hand_tracking_inference",
          "gesture",
          "cnn",
          "bilstm",
          "ocr",
          "qwen_inference",
          "qwen_smoke",
        ].includes(key),
      );

  return (
    <>
      <div className="page-heading heading-actions">
        <div>
          <h1>{diagnostics ? "System Diagnostics" : "Overview"}</h1>
          <p>
            {diagnostics
              ? "Inspect service availability and the local runtime."
              : "Monitor your local recognition workspace and its dependencies."}
          </p>
        </div>
        <Button
          variant="outline"
          disabled={query.isFetching}
          onClick={() => void query.refetch()}
        >
          <RefreshCw size={15} className={query.isFetching ? "spin" : ""} />{" "}
          {query.isFetching ? "Checking…" : "Refresh status"}
        </Button>
      </div>
      {query.isError && (
        <div className="callout error" role="alert">
          <AlertCircle size={19} />
          <div>
            <strong>Django is unreachable</strong>
            <p>Start the local backend on port 8000, then refresh status.</p>
          </div>
        </div>
      )}
      {data?.mysql === "unavailable" && (
        <div className="callout warning" role="status">
          <AlertCircle size={19} />
          <div>
            <strong>MySQL is unavailable</strong>
            <p>Django responded, but the database readiness check failed.</p>
          </div>
        </div>
      )}
      {query.isPending && (
        <p className="sr-only" role="status">
          Checking system services
        </p>
      )}
      {!diagnostics && (
        <section className="service-grid" aria-label="Core services">
          {essentials.map(({ key, name, detail, icon: Icon }) => (
            <article className="panel service-card" key={key}>
              <div className="service-card-top">
                <span className="service-icon">
                  <Icon size={20} />
                </span>
                <StatusPill state={state(key)} />
              </div>
              <h2>{name}</h2>
              <p>{detail}</p>
            </article>
          ))}
        </section>
      )}
      <div className={diagnostics ? "diagnostics-grid" : "dashboard-grid"}>
        <section className="panel service-panel">
          <div className="panel-heading">
            <span className="service-icon">
              {diagnostics ? <Activity size={18} /> : <Workflow size={18} />}
            </span>
            <div>
              <h2>{diagnostics ? "Service status" : "Recognition engines"}</h2>
              <p>
                {diagnostics
                  ? "Response from the system status endpoint."
                  : "Vision, OCR and local inference capabilities."}
              </p>
            </div>
          </div>
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th scope="col">Service</th>
                  <th scope="col">Status</th>
                </tr>
              </thead>
              <tbody>
                {rows.map(({ key, name, detail }) => (
                  <tr key={key}>
                    <th scope="row">
                      {name}
                      <small>{detail}</small>
                    </th>
                    <td>
                      <StatusPill
                        state={state(key)}
                        label={
                          key === "qwen_smoke" && state(key) === "available"
                            ? "Passed"
                            : undefined
                        }
                      />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {!diagnostics && (
            <Link className="panel-link" to="/diagnostics">
              Open system diagnostics <ArrowUpRight size={15} />
            </Link>
          )}
        </section>
        <div className="side-panels">
          <WorkspaceDetails data={data} />
          <section className="panel api-panel">
            <div className="panel-heading">
              <span className="service-icon">
                <Braces size={18} />
              </span>
              <div>
                <h2>API reference</h2>
                <p>Explore the local API in Swagger.</p>
              </div>
            </div>
            <a className="panel-link" href="/api/docs/">
              View API docs <ArrowUpRight size={15} />
            </a>
          </section>
        </div>
      </div>
    </>
  );
}
