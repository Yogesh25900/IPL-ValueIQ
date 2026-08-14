import { chartURL } from "../../api";
import { Card } from "./Card";

// Presents a backend-rendered analysis PNG inside a clean, framed card.
export function FigureImage({ folder, file, title, caption, className }) {
  return (
    <Card hover className={className}>
      {title && (
        <div className="px-5 pt-5 text-[15px] font-semibold text-slate-900 dark:text-slate-100">
          {title}
        </div>
      )}
      <div className="p-5">
        <div className="overflow-hidden rounded-lg border border-slate-100 bg-white dark:border-slate-800">
          <img src={chartURL(folder, file)} alt={caption || file} className="w-full" loading="lazy" />
        </div>
        {caption && (
          <p className="mt-3 text-[13px] leading-relaxed text-slate-500 dark:text-slate-400">
            {caption}
          </p>
        )}
      </div>
    </Card>
  );
}
