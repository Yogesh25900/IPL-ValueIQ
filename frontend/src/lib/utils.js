// Tiny classnames joiner (keeps us dependency-light; we manage class order ourselves).
export function cn(...args) {
  return args.flat(Infinity).filter(Boolean).join(" ");
}

export const cr = (v, digits = 2) =>
  v === null || v === undefined || Number.isNaN(Number(v))
    ? "—"
    : `₹${Number(v).toFixed(digits)} cr`;

export const pct = (v, digits = 0) =>
  v === null || v === undefined ? "—" : `${Number(v).toFixed(digits)}%`;
