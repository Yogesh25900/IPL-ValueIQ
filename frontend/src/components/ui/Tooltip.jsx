import { useState } from "react";
import { cn } from "../../lib/utils";

// Lightweight hover tooltip (no external dependency).
export function Tooltip({ content, children, className }) {
  const [open, setOpen] = useState(false);
  return (
    <span
      className={cn("relative inline-flex", className)}
      onMouseEnter={() => setOpen(true)}
      onMouseLeave={() => setOpen(false)}
      onFocus={() => setOpen(true)}
      onBlur={() => setOpen(false)}
      tabIndex={0}
    >
      {children}
      {open && (
        <span
          role="tooltip"
          className="pointer-events-none absolute bottom-full left-1/2 z-50 mb-2 w-max max-w-[240px] -translate-x-1/2 rounded-lg bg-slate-900 px-2.5 py-1.5 text-[12px] font-normal leading-snug text-white shadow-lg dark:bg-slate-700"
        >
          {content}
        </span>
      )}
    </span>
  );
}
