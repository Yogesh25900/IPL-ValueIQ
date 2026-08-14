import {
  Database,
  Filter,
  Boxes,
  Cpu,
  LineChart,
  Rocket,
  ShieldCheck,
} from "lucide-react";
import { PageHeader } from "../components/ui/PageHeader";
import { Card, CardContent } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";

const STEPS = [
  { icon: Database, title: "Data Understanding", tone: "text-blue-600 bg-blue-50 dark:bg-blue-500/10",
    text: "295,733 ball-by-ball deliveries and four auction files (2013–2025) unified into one clean table, with price units, roles, and nationality standardised." },
  { icon: Filter, title: "Data Preparation", tone: "text-violet-600 bg-violet-50 dark:bg-violet-500/10",
    text: "Surname-and-initial name matching, curated nationality repair, and 20 leakage-safe features using only seasons before each auction year." },
  { icon: Boxes, title: "Feature Engineering", tone: "text-amber-600 bg-amber-50 dark:bg-amber-500/10",
    text: "Career record, recent form, role, and origin. Missing values are preserved where they carry meaning (a batter has no bowling economy)." },
  { icon: Cpu, title: "Modelling", tone: "text-green-600 bg-green-50 dark:bg-green-500/10",
    text: "Baselines, Ridge, Random Forest, and XGBoost trained on log price with a smearing back-transform. XGBoost is the primary model." },
  { icon: LineChart, title: "Evaluation", tone: "text-rose-600 bg-rose-50 dark:bg-rose-500/10",
    text: "A strict temporal split (train ≤ 2023, test 2024–2025) with all preprocessing fitted on training data only, so no information leaks from the future." },
  { icon: Rocket, title: "Deployment", tone: "text-cyan-600 bg-cyan-50 dark:bg-cyan-500/10",
    text: "The model is served by a Flask API and consumed by this React dashboard, with SHAP interpretation and a fairness audit built in." },
];

export default function Methodology() {
  return (
    <>
      <PageHeader
        title="Methodology"
        description="A CRISP-DM pipeline run in short agile cycles, with an ethical review at every stage."
        actions={<Badge tone="brand">CRISP-DM · Agile</Badge>}
      />

      <div className="relative">
        <div className="absolute left-[27px] top-4 bottom-4 hidden w-px bg-slate-200 dark:bg-slate-800 sm:block" />
        <div className="space-y-4">
          {STEPS.map((s, i) => {
            const Icon = s.icon;
            return (
              <Card key={s.title} hover className="animate-fade-up">
                <CardContent className="flex gap-4">
                  <div className="relative flex flex-col items-center">
                    <div className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl ${s.tone}`}>
                      <Icon className="h-5 w-5" />
                    </div>
                  </div>
                  <div className="pt-1">
                    <div className="flex items-center gap-2">
                      <span className="text-[12px] font-semibold text-slate-400">STEP {i + 1}</span>
                      <h3 className="text-[15px] font-semibold text-slate-900 dark:text-slate-100">{s.title}</h3>
                    </div>
                    <p className="mt-1 text-sm leading-relaxed text-slate-600 dark:text-slate-300">{s.text}</p>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </div>

      <Card className="mt-6 border-green-100 bg-green-50/50 dark:border-green-500/20 dark:bg-green-500/5">
        <CardContent className="flex items-start gap-3">
          <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-green-600" />
          <div className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            <span className="font-semibold text-slate-800 dark:text-slate-100">Responsible by design.</span>{" "}
            Each cycle closed with an ethical review for possible harm and misuse, and the model is presented as a
            decision-support tool that keeps the final judgement with a human.
          </div>
        </CardContent>
      </Card>
    </>
  );
}
