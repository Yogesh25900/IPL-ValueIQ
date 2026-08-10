import { useEffect, useState } from "react";
import {
  Target,
  User,
  Swords,
  Shield,
  History,
  Zap,
  Sparkles,
  RotateCcw,
} from "lucide-react";
import { getJSON, postJSON } from "../api";
import { PageHeader } from "../components/ui/PageHeader";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Badge } from "../components/ui/Badge";
import { SelectField, TextField } from "../components/ui/Field";
import { Loading, ErrorState } from "../components/ui/State";
import { cr } from "../lib/utils";

const GROUPS = [
  { title: "Batting", icon: Swords, tone: "text-blue-600",
    keys: ["career_runs", "career_bat_avg", "career_bat_sr", "career_boundary_pct"] },
  { title: "Bowling", icon: Shield, tone: "text-green-600",
    keys: ["career_wickets", "career_bowl_econ", "career_bowl_avg", "career_dot_pct"] },
  { title: "Experience & Fielding", icon: History, tone: "text-violet-600",
    keys: ["career_matches", "career_seasons", "career_catches", "career_field_dismissals", "seasons_since_last"] },
  { title: "Recent Form (last season)", icon: Zap, tone: "text-amber-600",
    keys: ["recent_matches", "recent_runs", "recent_bat_sr", "recent_wickets", "recent_econ"] },
];

export default function Predict() {
  const [meta, setMeta] = useState(null);
  const [players, setPlayers] = useState([]);
  const [form, setForm] = useState({});
  const [picked, setPicked] = useState("");
  const [actual, setActual] = useState(null);
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);

  useEffect(() => {
    Promise.all([getJSON("/feature-meta"), getJSON("/players")])
      .then(([mt, pl]) => {
        setMeta(mt);
        setPlayers(pl);
        const init = {};
        mt.numeric.forEach((f) => (init[f.name] = f.median));
        mt.categorical.forEach((f) => (init[f.name] = f.options[0]));
        setForm(init);
      })
      .catch(() => setError(true));
  }, []);

  const metaFor = (name) => meta.numeric.find((f) => f.name === name);
  const set = (k, v) => setForm((f) => ({ ...f, [k]: v }));

  const loadPlayer = (id) => {
    setPicked(id);
    setResult(null);
    const pl = players.find((x) => x.id === id);
    if (!pl) {
      setActual(null);
      return;
    }
    const filled = { ...form };
    Object.entries(pl.features).forEach(([k, v]) => {
      if (v !== null) filled[k] = v;
    });
    setForm(filled);
    setActual(pl.actual_cr);
  };

  const reset = () => {
    const init = {};
    meta.numeric.forEach((f) => (init[f.name] = f.median));
    meta.categorical.forEach((f) => (init[f.name] = f.options[0]));
    setForm(init);
    setPicked("");
    setActual(null);
    setResult(null);
  };

  const predict = () => {
    setBusy(true);
    postJSON("/predict", { features: form })
      .then((r) => setResult(r.predicted_cr))
      .finally(() => setBusy(false));
  };

  if (error) return <ErrorState />;
  if (!meta) return <Loading label="Loading prediction form" />;

  const diff = result !== null && actual !== null ? result - actual : null;

  return (
    <>
      <PageHeader
        title="Predict Value"
        description="Enter a player's pre-auction statistics, or autofill from a real player, to estimate their auction value."
        actions={
          <Button variant="outline" size="sm" onClick={reset}>
            <RotateCcw className="h-4 w-4" /> Reset
          </Button>
        }
      />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Form */}
        <div className="space-y-6 lg:col-span-2">
          <Card>
            <CardHeader>
              <div>
                <CardTitle className="flex items-center gap-2">
                  <User className="h-4 w-4 text-slate-400" /> Player Profile
                </CardTitle>
                <CardDescription>Role, nationality, and a quick autofill</CardDescription>
              </div>
            </CardHeader>
            <CardContent className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <SelectField
                label="Autofill from player"
                value={picked}
                onChange={(e) => loadPlayer(e.target.value)}
                options={[{ value: "", label: "— choose —" }, ...players.map((p) => ({ value: p.id, label: p.label }))]}
              />
              {meta.categorical.map((f) => (
                <SelectField
                  key={f.name}
                  label={f.label}
                  value={form[f.name]}
                  onChange={(e) => set(f.name, e.target.value)}
                  options={f.options}
                />
              ))}
            </CardContent>
          </Card>

          {GROUPS.map((g) => {
            const Icon = g.icon;
            return (
              <Card key={g.title}>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Icon className={`h-4 w-4 ${g.tone}`} /> {g.title}
                  </CardTitle>
                </CardHeader>
                <CardContent className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                  {g.keys.map((k) => {
                    const fm = metaFor(k);
                    if (!fm) return null;
                    return (
                      <TextField
                        key={k}
                        type="number"
                        label={fm.label}
                        hint={`med ${fm.median}`}
                        value={form[k] ?? ""}
                        onChange={(e) => set(k, e.target.value)}
                      />
                    );
                  })}
                </CardContent>
              </Card>
            );
          })}
        </div>

        {/* Result (sticky) */}
        <div className="lg:col-span-1">
          <div className="lg:sticky lg:top-24 space-y-4">
            <Card className="overflow-hidden">
              <div className="bg-gradient-to-br from-blue-600 to-indigo-600 px-5 py-6 text-white">
                <div className="flex items-center gap-2 text-sm font-medium text-blue-100">
                  <Target className="h-4 w-4" /> Predicted auction value
                </div>
                <div className="mt-2 text-4xl font-bold tracking-tight">
                  {result !== null ? cr(result) : "—"}
                </div>
                {diff !== null && (
                  <div className="mt-3 flex items-center gap-2 text-sm">
                    <span className="text-blue-100">Actual {cr(actual)}</span>
                    <Badge tone={diff >= 0 ? "success" : "danger"} className="!bg-white/15 !text-white !ring-white/20">
                      {diff >= 0 ? "+" : ""}
                      {diff.toFixed(2)} cr
                    </Badge>
                  </div>
                )}
              </div>
              <CardContent>
                <Button size="lg" className="w-full" onClick={predict} disabled={busy}>
                  <Sparkles className="h-4 w-4" />
                  {busy ? "Predicting…" : "Predict value"}
                </Button>
                <p className="mt-3 text-[12px] leading-relaxed text-slate-500 dark:text-slate-400">
                  The estimate reflects performance only. For marquee players it acts as a floor, since
                  bidding wars and brand value sit outside the data.
                </p>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </>
  );
}
