import {
  Activity,
  BookOpen,
  BrainCircuit,
  Database,
  Hand,
  LayoutGrid,
  MessageSquare,
  ScanText,
  Settings,
  Workflow,
} from "lucide-react";

export const groups = [
  {
    label: "Workspace",
    items: [
      { path: "/", label: "Overview", icon: LayoutGrid },
      {
        path: "/air-writing",
        label: "Air Writing",
        icon: Hand,
        phase: "Phases 3–6",
        summary:
          "Capture hand movements and turn fingertip trajectories into written text.",
      },
      {
        path: "/ocr",
        label: "OCR Scanner",
        icon: ScanText,
        phase: "Phase 12",
        summary: "Extract handwriting and printed text from images.",
      },
      {
        path: "/assistant",
        label: "AI Assistant",
        icon: MessageSquare,
        phase: "Phases 16–19",
        summary:
          "Correct and refine recognized text with local language tools.",
      },
      {
        path: "/history",
        label: "Writing History",
        icon: BookOpen,
        phase: "Phase 22",
        summary: "Review, personalize and export previous writing sessions.",
      },
    ],
  },
  {
    label: "Development",
    items: [
      {
        path: "/datasets",
        label: "Dataset Studio",
        icon: Database,
        phase: "Phases 7–9",
        summary: "Collect, validate and version examples for model training.",
      },
      {
        path: "/training",
        label: "Model Training",
        icon: BrainCircuit,
        phase: "Phase 20",
        summary: "Run background training jobs and inspect evaluation results.",
      },
      {
        path: "/models",
        label: "Model Manager",
        icon: Workflow,
        phase: "Phases 10–15",
        summary: "Inspect recognition checkpoints and track model versions.",
      },
    ],
  },
  {
    label: "System",
    items: [
      { path: "/diagnostics", label: "System Diagnostics", icon: Activity },
      { path: "/settings", label: "Settings", icon: Settings },
    ],
  },
];
export const routes = groups.flatMap(({ items }) => items);
