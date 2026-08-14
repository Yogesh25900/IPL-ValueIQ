import {
  Database,
  Target,
  Crosshair,
  Activity,
  ArrowRight,
  TrendingUp,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  Cell,
} from "recharts";
import { useApi } from "../hooks/useApi";
import { KpiCard } from "../components/ui/KpiCard";
import { PageHeader } from "../components/ui/PageHeader";
import { ChartCard } from "../components/ui/ChartCard";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Badge } from "../components/ui/Badge";
import { DataTable } from "../components/ui/DataTable";
import { Loading, ErrorState } from "../components/ui/State";
import { CHART, ChartTooltip } from "../lib/chart";
import { cr } from "../lib/utils";

const errCell = (v) => (
  <span className={v >= 0 ? "font-medium text-green-600 dark:text-green-400" : "font-medium text-red-500"}>
    {v >= 0 ? "+" : ""}
    {v} cr
  </span>
);

const PRED_COLUMNS = [
  { accessorKey: "player", header: "Player", cell: (c) => <span className="font-medium text-slate-800 dark:text-slate-100">{c.getValue()}</span> },
  { accessorKey: "year", header: "Year" },
  { accessorKey: "role", header: "Role", cell: (c) => <Badge tone="neutral">{c.getValue()}</Badge> },
  { accessorKey: "price_cr", header: "Actual", cell: (c) => cr(c.getValue()) },
  { accessorKey: "pred_cr", header: "Predicted", cell: (c) => cr(c.getValue()) },
  { accessorKey: "signed_error_cr", header: "Error", cell: (c) => errCell(c.getValue()) },
];

export default function Dashboard({ onNavigate }) {
  const overview = useApi("/overview");
  const comparison = useApi("/model-comparison");
  const preds = useApi("/test-predictions");

  if (overview.loading) return <Loading label="Loading dashboard" />;
  if (overview.error || !overview.data) return <ErrorState />;

  const m = overview.data.metrics;
  const p = overview.data.price_summary;
  const compData = (comparison.data || []).map((r) => ({
    model: r.model.replace("Baseline: ", "").replace(" (primary)", ""),
    MAE: r.MAE_cr,
    primary: r.model.includes("XGBoost"),
  }));

  return (
    <>
      <PageHeader
        title="Dashboard"
        description="A machine-learning model that estimates male IPL auction value from prior-season performance. Trained up to 2023, tested on 2024–2025 with no leakage."
        actions={
          <Button onClick={() => onNavigate("predict")}>
            <Target className="h-4 w-4" />
            Predict a value
          </Button>
        }
      />

      {/* KPI row */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard icon={Database} tone="brand" value={m.total_rows} label="Player Auctions"
          hint={`${m.train_rows} train · ${m.test_rows} test`} tooltip="Total player-auction records built from ball-by-ball data (2013–2025)." />
        <KpiCard icon={Target} tone="success" value={cr(m.test_mae_cr)} label="Test Mean Error (MAE)"
          trend={{ dir: "up", label: "15% vs baseline" }} tooltip="Average absolute error on the held-out 2024–2025 auctions." />
        <KpiCard icon={Crosshair} tone="amber" value={`${m.within2cr_pct}%`} label="Within ₹2 cr"
          hint="of real price" tooltip="Share of test predictions within 2 crore of the actual price." />
        <KpiCard icon={Activity} tone="violet" value={m.test_r2_log} label="R² (log price)"
          hint={`R² (crore) ≈ ${m.test_r2_cr}`} tooltip="Explains ~a third of variation on the log scale; near zero on the raw crore scale because marquee bids dominate." />
      </div>

      {/* Summary + performance */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <div>
              <CardTitle>Project Summary</CardTitle>
              <CardDescription>What the model does and where it can be trusted</CardDescription>
            </div>
            <Badge tone="brand">RQ1 · RQ2</Badge>
          </CardHeader>
          <CardContent className="space-y-4 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            <p>
              The model learns from twenty leakage-safe features covering career record, recent form,
              role and origin. XGBoost is the primary model for its stability and interpretability.
              It gives a fair, steady valuation for the broad market of players.
            </p>
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
              {[
                ["Median price", cr(p.median_cr)],
                ["Mean price", cr(p.mean_cr)],
                ["Most expensive", cr(p.max_cr)],
              ].map(([k, v]) => (
                <div key={k} className="rounded-lg border border-slate-100 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-800/40">
                  <div className="text-xs text-slate-500 dark:text-slate-400">{k}</div>
                  <div className="mt-0.5 text-lg font-semibold text-slate-900 dark:text-white">{v}</div>
                </div>
              ))}
            </div>
            <div className="flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-[13px] text-amber-800 dark:border-amber-500/20 dark:bg-amber-500/10 dark:text-amber-200">
              <TrendingUp className="mt-0.5 h-4 w-4 shrink-0" />
              <span>
                Honest limit: the model predicts the broad market well but cannot capture the premium
                paid in marquee bidding wars. Use it as a floor for star players, not a point estimate.
              </span>
            </div>
          </CardContent>
        </Card>

        <ChartCard title="Model Performance" description="Mean absolute error, lower is better (crore)">
          <ResponsiveContainer width="100%" height={230}>
            <BarChart data={compData} layout="vertical" margin={{ left: 8, right: 16 }}>
              <CartesianGrid horizontal={false} stroke={CHART.grid} strokeDasharray="3 3" />
              <XAxis type="number" stroke={CHART.axis} fontSize={11} tickLine={false} axisLine={false} />
              <YAxis type="category" dataKey="model" width={92} stroke={CHART.axis} fontSize={11} tickLine={false} axisLine={false} />
              <Tooltip cursor={{ fill: "rgba(37,99,235,0.06)" }} content={<ChartTooltip unit=" cr" />} />
              <Bar dataKey="MAE" radius={[0, 6, 6, 0]} barSize={18}>
                {compData.map((d, i) => (
                  <Cell key={i} fill={d.primary ? CHART.blue : CHART.blueSoft} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          <p className="mt-1 text-[12px] text-slate-400">Highlighted bar is the deployed XGBoost model.</p>
        </ChartCard>
      </div>

      {/* Top features + notable predictions */}
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <div>
              <CardTitle>Top Value Drivers</CardTitle>
              <CardDescription>Strongest predictors (SHAP)</CardDescription>
            </div>
          </CardHeader>
          <CardContent className="space-y-2">
            {(overview.data.top_features || []).map((f, i) => (
              <div key={f} className="flex items-center gap-3 rounded-lg border border-slate-100 px-3 py-2 dark:border-slate-800">
                <span className="flex h-6 w-6 items-center justify-center rounded-md bg-blue-50 text-[12px] font-semibold text-blue-600 dark:bg-blue-500/10 dark:text-blue-300">
                  {i + 1}
                </span>
                <span className="text-sm capitalize text-slate-700 dark:text-slate-200">
                  {f.replaceAll("_", " ")}
                </span>
              </div>
            ))}
            <Button variant="ghost" size="sm" className="mt-1 w-full" onClick={() => onNavigate("insights")}>
              View full SHAP analysis <ArrowRight className="h-4 w-4" />
            </Button>
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader>
            <div>
              <CardTitle>Notable Test Predictions</CardTitle>
              <CardDescription>Actual vs predicted on unseen 2024–2025 auctions</CardDescription>
            </div>
          </CardHeader>
          <CardContent>
            {preds.loading ? (
              <Loading />
            ) : preds.error ? (
              <ErrorState />
            ) : (
              <DataTable
                columns={PRED_COLUMNS}
                data={preds.data}
                searchKey="player"
                searchPlaceholder="Search players…"
                pageSize={6}
              />
            )}
          </CardContent>
        </Card>
      </div>
    </>
  );
}
