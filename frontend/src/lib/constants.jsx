import {
  LayoutDashboard,
  Target,
  BarChart3,
  Scale,
  PieChart,
  Workflow,
  Cpu,
} from "lucide-react";

// Pages in the left navigation. `key` is the route id used by the shell.
export const NAV = [
  { key: "dashboard", label: "Dashboard", icon: LayoutDashboard, group: "Overview" },
  { key: "predict", label: "Predict Value", icon: Target, group: "Overview" },
  { key: "insights", label: "Insights", tag: "RQ1", icon: BarChart3, group: "Analysis" },
  { key: "fairness", label: "Fairness", tag: "RQ2", icon: Scale, group: "Analysis" },
  { key: "eda", label: "Exploratory Analysis", icon: PieChart, group: "Analysis" },
  { key: "methodology", label: "Methodology", icon: Workflow, group: "Reference" },
  { key: "about", label: "About Model", icon: Cpu, group: "Reference" },
];

export const MODEL_VERSION = "XGBoost v2.0";

// Small inline GitHub mark (lucide deprecated brand icons, so we ship our own).
export function GithubMark({ className }) {
  return (
    <svg viewBox="0 0 24 24" fill="currentColor" className={className} aria-hidden="true">
      <path d="M12 .5C5.73.5.5 5.73.5 12a11.5 11.5 0 0 0 7.86 10.93c.58.1.79-.25.79-.56v-2c-3.2.7-3.88-1.36-3.88-1.36-.53-1.34-1.3-1.7-1.3-1.7-1.06-.72.08-.71.08-.71 1.17.08 1.79 1.2 1.79 1.2 1.04 1.79 2.73 1.27 3.4.97.1-.76.4-1.27.74-1.56-2.56-.29-5.26-1.28-5.26-5.7 0-1.26.45-2.29 1.2-3.1-.12-.29-.52-1.46.11-3.05 0 0 .98-.31 3.2 1.18a11.1 11.1 0 0 1 5.83 0c2.22-1.5 3.2-1.18 3.2-1.18.63 1.59.23 2.76.11 3.05.75.81 1.2 1.84 1.2 3.1 0 4.43-2.7 5.4-5.28 5.69.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.73 18.27.5 12 .5Z" />
    </svg>
  );
}
