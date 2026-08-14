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
import { Lightbulb } from "lucide-react";
import { useApi } from "../hooks/useApi";
import { PageHeader } from "../components/ui/PageHeader";
import { ChartCard } from "../components/ui/ChartCard";
import { Card, CardContent } from "../components/ui/Card";
import { FigureImage } from "../components/ui/FigureImage";
import { Loading, ErrorState } from "../components/ui/State";
import { CHART, ChartTooltip } from "../lib/chart";

export default function Insights() {
  const imp = useApi("/feature-importance");

  const data = imp.data
    ? [...imp.data].reverse().map((r) => ({ name: r.label, value: Number(r.mean_abs_shap.toFixed(3)) }))
    : [];

  return (
    <>
      <PageHeader
        title="Insights — What Drives Value"
        description="Research Question 1: which performance features most influence auction value, and how much can be predicted from performance alone."
      />

      <Card className="mb-6 border-blue-100 bg-blue-50/50 dark:border-blue-500/20 dark:bg-blue-500/5">
        <CardContent className="flex items-start gap-3 py-4">
          <Lightbulb className="mt-0.5 h-5 w-5 shrink-0 text-blue-600" />
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            Recent match availability and nationality are the strongest drivers, ahead of career batting
            totals. Franchises pay for who is playing and performing now. The nationality effect reflects
            the overseas-scarcity premium, not a judgement of skill.
          </p>
        </CardContent>
      </Card>

      <ChartCard
        title="Feature Importance (SHAP)"
        description="Average absolute impact on the predicted price, log-price units"
        className="mb-6"
      >
        {imp.loading ? (
          <Loading />
        ) : imp.error ? (
          <ErrorState />
        ) : (
          <ResponsiveContainer width="100%" height={420}>
            <BarChart data={data} layout="vertical" margin={{ left: 16, right: 24 }}>
              <CartesianGrid horizontal={false} stroke={CHART.grid} strokeDasharray="3 3" />
              <XAxis type="number" stroke={CHART.axis} fontSize={11} tickLine={false} axisLine={false} />
              <YAxis type="category" dataKey="name" width={150} stroke={CHART.axis} fontSize={12} tickLine={false} axisLine={false} />
              <Tooltip cursor={{ fill: "rgba(37,99,235,0.06)" }} content={<ChartTooltip />} />
              <Bar dataKey="value" name="mean |SHAP|" radius={[0, 6, 6, 0]} barSize={16}>
                {data.map((_, i) => (
                  <Cell key={i} fill={i >= data.length - 2 ? CHART.blue : CHART.blueSoft} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        )}
      </ChartCard>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <FigureImage
          folder="eval"
          file="02_shap_beeswarm.png"
          title="How each feature pushes price"
          caption="SHAP beeswarm. Red points are high feature values, blue are low. For recent form, high values push price up; being Indian pushes price down, which is the overseas premium."
        />
        <FigureImage
          folder="eval"
          file="03_predicted_vs_actual.png"
          title="Predicted vs actual"
          caption="Cheap players sit near the line of perfect prediction; marquee players fall well below it, showing systematic under-prediction of stars."
        />
        <FigureImage
          folder="eval"
          file="04_error_by_tier.png"
          title="Error grows with price"
          caption="Median error by price tier. The model is reliable for the broad market and unreliable for marquee names."
        />
        <FigureImage
          folder="eval"
          file="05_ridge_coefficients.png"
          title="Linear cross-check"
          caption="Ridge coefficients rely on broadly the same recent-form and experience features SHAP identified, which strengthens the finding."
        />
      </div>
    </>
  );
}
