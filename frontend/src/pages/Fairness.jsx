import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  Cell,
  ReferenceLine,
} from "recharts";
import { ShieldCheck } from "lucide-react";
import { useApi } from "../hooks/useApi";
import { PageHeader } from "../components/ui/PageHeader";
import { ChartCard } from "../components/ui/ChartCard";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "../components/ui/Card";
import { DataTable } from "../components/ui/DataTable";
import { FigureImage } from "../components/ui/FigureImage";
import { Loading, ErrorState } from "../components/ui/State";
import { CHART, ChartTooltip } from "../lib/chart";
import { cr } from "../lib/utils";

const COLUMNS = [
  { accessorKey: "group", header: "Group", cell: (c) => <span className="font-medium text-slate-800 dark:text-slate-100">{c.getValue()}</span> },
  { accessorKey: "n", header: "n" },
  { accessorKey: "mean_actual", header: "Avg actual", cell: (c) => cr(c.getValue()) },
  { accessorKey: "mean_pred", header: "Avg predicted", cell: (c) => cr(c.getValue()) },
  {
    accessorKey: "median_signed_error",
    header: "Median signed error",
    cell: (c) => {
      const v = c.getValue();
      return (
        <span className={v >= 0 ? "font-medium text-green-600 dark:text-green-400" : "font-medium text-red-500"}>
          {v >= 0 ? "+" : ""}
          {v} cr
        </span>
      );
    },
  },
];

function SignedBar({ rows }) {
  const data = rows.map((r) => ({ name: r.group, value: r.median_signed_error }));
  return (
    <ResponsiveContainer width="100%" height={200}>
      <BarChart data={data} margin={{ left: 0, right: 8, top: 8 }}>
        <CartesianGrid vertical={false} stroke={CHART.grid} strokeDasharray="3 3" />
        <XAxis dataKey="name" stroke={CHART.axis} fontSize={11} tickLine={false} axisLine={false} interval={0} />
        <YAxis stroke={CHART.axis} fontSize={11} tickLine={false} axisLine={false} />
        <Tooltip cursor={{ fill: "rgba(37,99,235,0.06)" }} content={<ChartTooltip unit=" cr" />} />
        <ReferenceLine y={0} stroke={CHART.axis} />
        <Bar dataKey="value" name="signed error" radius={[6, 6, 0, 0]} barSize={38}>
          {data.map((d, i) => (
            <Cell key={i} fill={d.value >= 0 ? CHART.green : CHART.red} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

function Section({ title, description, rows }) {
  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
      <ChartCard title={title} description={description}>
        <SignedBar rows={rows} />
      </ChartCard>
      <Card hover>
        <CardHeader>
          <CardTitle>{title} — detail</CardTitle>
          <CardDescription>Negative means the model prices the group below the market</CardDescription>
        </CardHeader>
        <CardContent>
          <DataTable columns={COLUMNS} data={rows} pageSize={5} />
        </CardContent>
      </Card>
    </div>
  );
}

export default function Fairness() {
  const { data, loading, error } = useApi("/fairness");

  return (
    <>
      <PageHeader
        title="Fairness Audit"
        description="Research Question 2: does the model show systematic bias across player groups, and if so is it caused by the model or by real market structure?"
      />

      <Card className="mb-6 border-green-100 bg-green-50/50 dark:border-green-500/20 dark:bg-green-500/5">
        <CardContent className="flex items-start gap-3 py-4">
          <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-green-600" />
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            We <b>audit</b> for group bias rather than forcing constraints. A signed error near zero means the
            model is even-handed. The model mirrors real, lawful market structure such as the overseas-scarcity
            premium and the star premium on veterans, rather than inventing demographic bias.
          </p>
        </CardContent>
      </Card>

      {loading ? (
        <Loading label="Running fairness audit" />
      ) : error || !data ? (
        <ErrorState />
      ) : (
        <div className="space-y-6">
          <Section title="By Nationality" description="Indian vs Overseas, median signed error (crore)" rows={data.origin} />
          <Section title="By Role" description="Batter, bowler, all-rounder, wicketkeeper" rows={data.role} />
          <Section title="By Career Stage" description="Career length as an age proxy" rows={data.career_stage} />

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
            <FigureImage folder="fairness" file="01_bias_by_origin.png" caption="Signed error by nationality." />
            <FigureImage folder="fairness" file="02_bias_by_role.png" caption="Signed error by role (wicketkeeper n=3, not reliable)." />
            <FigureImage folder="fairness" file="03_bias_by_career_stage.png" caption="Signed error by career stage." />
          </div>
        </div>
      )}
    </>
  );
}
