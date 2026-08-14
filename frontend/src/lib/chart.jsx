// Shared chart styling so every Recharts view looks like one product.
export const CHART = {
  blue: "#2563eb",
  blueSoft: "#93c5fd",
  green: "#16a34a",
  amber: "#f59e0b",
  red: "#dc2626",
  violet: "#7c3aed",
  grid: "#e2e8f0",
  gridDark: "#1e293b",
  axis: "#94a3b8",
};

export function ChartTooltip({ active, payload, label, unit = "", formatter }) {
  if (!active || !payload || !payload.length) return null;
  return (
    <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-[12px] shadow-lg dark:border-slate-700 dark:bg-slate-800">
      {label !== undefined && (
        <div className="mb-1 font-medium text-slate-700 dark:text-slate-200">{label}</div>
      )}
      {payload.map((p) => (
        <div key={p.dataKey} className="flex items-center gap-2 text-slate-600 dark:text-slate-300">
          <span className="h-2 w-2 rounded-full" style={{ background: p.color || p.fill }} />
          <span className="text-slate-500 dark:text-slate-400">{p.name}:</span>
          <span className="font-semibold text-slate-800 dark:text-slate-100">
            {formatter ? formatter(p.value) : p.value}
            {unit}
          </span>
        </div>
      ))}
    </div>
  );
}
