import { cn } from "../../lib/utils";

const TONES = {
  neutral:
    "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300",
  brand: "bg-blue-50 text-blue-700 dark:bg-blue-500/10 dark:text-blue-300",
  success:
    "bg-green-50 text-green-700 dark:bg-green-500/10 dark:text-green-300",
  warning:
    "bg-amber-50 text-amber-700 dark:bg-amber-500/10 dark:text-amber-300",
  danger: "bg-red-50 text-red-700 dark:bg-red-500/10 dark:text-red-300",
};

export function Badge({ tone = "neutral", className, ...props }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-medium ring-1 ring-inset ring-black/5 dark:ring-white/5",
        TONES[tone],
        className
      )}
      {...props}
    />
  );
}
