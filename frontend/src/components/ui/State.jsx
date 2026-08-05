import { AlertCircle, Loader2 } from "lucide-react";
import { cn } from "../../lib/utils";

export function Skeleton({ className }) {
  return (
    <div
      className={cn(
        "animate-pulse rounded-md bg-slate-200/70 dark:bg-slate-800",
        className
      )}
    />
  );
}

export function Loading({ label = "Loading data" }) {
  return (
    <div className="flex items-center gap-2 py-10 text-sm text-slate-500 dark:text-slate-400">
      <Loader2 className="h-4 w-4 animate-spin" />
      {label}…
    </div>
  );
}

export function ErrorState({ message = "Could not reach the model API." }) {
  return (
    <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800 dark:border-amber-500/20 dark:bg-amber-500/10 dark:text-amber-200">
      <AlertCircle className="mt-0.5 h-5 w-5 shrink-0" />
      <div>
        <p className="font-medium">{message}</p>
        <p className="mt-0.5 text-amber-700/80 dark:text-amber-200/70">
          Start the backend with{" "}
          <code className="rounded bg-amber-100 px-1 dark:bg-amber-500/20">
            python backend/app.py
          </code>{" "}
          then reload.
        </p>
      </div>
    </div>
  );
}
