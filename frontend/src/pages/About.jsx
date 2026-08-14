import { Cpu, Boxes, GitBranch, ScrollText, CheckCircle2 } from "lucide-react";
import { useApi } from "../hooks/useApi";
import { PageHeader } from "../components/ui/PageHeader";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";
import { Loading, ErrorState } from "../components/ui/State";
import { MODEL_VERSION } from "../lib/constants";
import { cr } from "../lib/utils";

const STACK = [
  ["Model", "XGBoost (gradient-boosted trees)"],
  ["Language", "Python 3.10"],
  ["Libraries", "scikit-learn, XGBoost, SHAP, pandas"],
  ["Backend", "Flask REST API"],
  ["Frontend", "React, Tailwind CSS, Recharts"],
  ["Interpretability", "SHAP values"],
];

export default function About() {
  const { data, loading, error } = useApi("/overview");

  return (
    <>
      <PageHeader
        title="About the Model"
        description="A model card summarising performance, data, and the honest limits of this valuation system."
        actions={<Badge tone="success"><span className="h-1.5 w-1.5 rounded-full bg-green-500" />{MODEL_VERSION}</Badge>}
      />

      {loading ? (
        <Loading />
      ) : error || !data ? (
        <ErrorState />
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <Card hover>
            <CardHeader>
              <div>
                <CardTitle className="flex items-center gap-2"><Cpu className="h-4 w-4 text-blue-600" /> Performance</CardTitle>
                <CardDescription>Held-out test set (2024–2025, 216 auctions)</CardDescription>
              </div>
            </CardHeader>
            <CardContent className="grid grid-cols-2 gap-3">
              {[
                ["Mean error (MAE)", cr(data.metrics.test_mae_cr)],
                ["RMSE", cr(data.metrics.test_rmse_cr)],
                ["R² (log price)", data.metrics.test_r2_log],
                ["R² (crore)", data.metrics.test_r2_cr],
                ["Within ₹2 cr", `${data.metrics.within2cr_pct}%`],
                ["Records", data.metrics.total_rows],
              ].map(([k, v]) => (
                <div key={k} className="rounded-lg border border-slate-100 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-800/40">
                  <div className="text-xs text-slate-500 dark:text-slate-400">{k}</div>
                  <div className="mt-0.5 text-lg font-semibold text-slate-900 dark:text-white">{v}</div>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card hover>
            <CardHeader>
              <CardTitle className="flex items-center gap-2"><Boxes className="h-4 w-4 text-violet-600" /> Technical Stack</CardTitle>
            </CardHeader>
            <CardContent className="divide-y divide-slate-100 dark:divide-slate-800">
              {STACK.map(([k, v]) => (
                <div key={k} className="flex items-center justify-between py-2.5 text-sm">
                  <span className="text-slate-500 dark:text-slate-400">{k}</span>
                  <span className="font-medium text-slate-800 dark:text-slate-200">{v}</span>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card hover>
            <CardHeader>
              <CardTitle className="flex items-center gap-2"><GitBranch className="h-4 w-4 text-green-600" /> Dataset</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm text-slate-600 dark:text-slate-300">
              {[
                "832 player-auction records (2013–2025)",
                "295,733 ball-by-ball deliveries from Cricsheet",
                "20 leakage-safe engineered features",
                "Temporal split: 616 train / 216 test",
              ].map((t) => (
                <div key={t} className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 shrink-0 text-green-500" /> {t}
                </div>
              ))}
            </CardContent>
          </Card>

          <Card hover className="border-amber-100 bg-amber-50/40 dark:border-amber-500/20 dark:bg-amber-500/5">
            <CardHeader>
              <CardTitle className="flex items-center gap-2"><ScrollText className="h-4 w-4 text-amber-600" /> Honest Limitations</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-sm leading-relaxed text-slate-600 dark:text-slate-300">
              <p>Performance explains about a third of price on the log scale but almost none on the raw crore scale, because a few marquee bidding wars dominate the money.</p>
              <p>The model cannot predict star retention premiums and should be read as a floor for marquee players. Career length stands in for age, and it covers male players only.</p>
            </CardContent>
          </Card>
        </div>
      )}
    </>
  );
}
