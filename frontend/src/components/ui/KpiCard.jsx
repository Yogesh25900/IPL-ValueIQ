import { Info, TrendingUp, TrendingDown } from "lucide-react";
import { Card } from "./Card";
import { Tooltip } from "./Tooltip";
import { cn } from "../../lib/utils";

const TONES = {
  brand: "bg-blue-50 text-blue-600 dark:bg-blue-500/10 dark:text-blue-400",
  success: "bg-green-50 text-green-600 dark:bg-green-500/10 dark:text-green-400",
  amber: "bg-amber-50 text-amber-600 dark:bg-amber-500/10 dark:text-amber-400",
  violet: "bg-violet-50 text-violet-600 dark:bg-violet-500/10 dark:text-violet-400",
};

export function KpiCard({ icon: Icon, value, label, hint, tone = "brand", trend, tooltip }) {
  const TrendIcon = trend?.dir === "down" ? TrendingDown : TrendingUp;
  return (
    <Card hover className="animate-fade-up p-5">
      <div className="flex items-start justify-between">
        <div className={cn("flex h-10 w-10 items-center justify-center rounded-lg", TONES[tone])}>
          <Icon className="h-5 w-5" />
        </div>
        {tooltip && (
          <Tooltip content={tooltip}>
            <Info className="h-4 w-4 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200" />
          </Tooltip>
        )}
      </div>
      <div className="mt-4 text-3xl font-semibold tracking-tight text-slate-900 dark:text-white">
        {value}
      </div>
      <div className="mt-1 text-sm font-medium text-slate-600 dark:text-slate-300">
        {label}
      </div>
      <div className="mt-2 flex items-center gap-1.5 text-[12px] text-slate-400 dark:text-slate-500">
        {trend && (
          <span
            className={cn(
              "inline-flex items-center gap-0.5 font-medium",
              trend.dir === "down" ? "text-red-500" : "text-green-600 dark:text-green-400"
            )}
          >
            <TrendIcon className="h-3.5 w-3.5" />
            {trend.label}
          </span>
        )}
        {hint && <span>{hint}</span>}
      </div>
    </Card>
  );
}
