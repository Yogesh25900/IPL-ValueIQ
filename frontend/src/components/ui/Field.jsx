import { ChevronDown } from "lucide-react";
import { cn } from "../../lib/utils";

export function FieldLabel({ children, hint }) {
  return (
    <label className="mb-1.5 flex items-center justify-between text-[13px] font-medium text-slate-600 dark:text-slate-300">
      <span>{children}</span>
      {hint && <span className="font-normal text-slate-400">{hint}</span>}
    </label>
  );
}

const inputBase =
  "w-full rounded-lg border border-slate-200 bg-white px-3 text-sm text-slate-900 shadow-sm transition-colors placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-100";

export function TextField({ label, hint, className, ...props }) {
  return (
    <div className={className}>
      {label && <FieldLabel hint={hint}>{label}</FieldLabel>}
      <input className={cn(inputBase, "h-10")} {...props} />
    </div>
  );
}

export function SelectField({ label, hint, options, className, ...props }) {
  return (
    <div className={className}>
      {label && <FieldLabel hint={hint}>{label}</FieldLabel>}
      <div className="relative">
        <select className={cn(inputBase, "h-10 appearance-none pr-9")} {...props}>
          {options.map((o) => (
            <option key={o.value ?? o} value={o.value ?? o}>
              {o.label ?? o}
            </option>
          ))}
        </select>
        <ChevronDown className="pointer-events-none absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
      </div>
    </div>
  );
}

export function SliderField({ label, value, min, max, step = 1, onChange, unit, className }) {
  return (
    <div className={className}>
      <FieldLabel>
        {label}
        <span className="ml-2 font-semibold text-blue-600 dark:text-blue-400">
          {value}
          {unit ? ` ${unit}` : ""}
        </span>
      </FieldLabel>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="h-1.5 w-full cursor-pointer appearance-none rounded-full bg-slate-200 accent-blue-600 dark:bg-slate-700"
      />
    </div>
  );
}
