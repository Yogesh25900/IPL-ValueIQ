import { PageHeader } from "../components/ui/PageHeader";
import { FigureImage } from "../components/ui/FigureImage";

const CHARTS = [
  ["01_price_distribution.png", "Price distribution", "Auction prices are heavily right-skewed. Most players are cheap and a thin tail of stars is very expensive."],
  ["02_price_log_distribution.png", "Log price distribution", "After a log transform the target is roughly symmetric, which is why the models are trained on log price."],
  ["03_price_by_role.png", "Price by role", "All-rounders and specialist batters tend to command a premium."],
  ["04_price_by_origin.png", "Price by origin", "Overseas players carry a visible premium, reflecting the four-player overseas limit."],
  ["05_price_trend_by_year.png", "Price trend by year", "Spending shifts over seasons, which supports a time-based train/test split."],
  ["06_rows_per_year.png", "Usable players per year", "The real sample size available for modelling in each auction year."],
  ["07_runs_vs_price.png", "Career runs vs price", "A positive but noisy relationship, an early sign performance alone will not explain most of the price."],
  ["08_correlation_heatmap.png", "Correlation heatmap", "Volume features move together strongly, while every feature has only a weak direct link with price."],
];

export default function Exploratory() {
  return (
    <>
      <PageHeader
        title="Exploratory Analysis"
        description="Understanding the data before modelling. Each chart carries a one-line takeaway that guided the design."
      />
      <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
        {CHARTS.map(([file, title, caption]) => (
          <FigureImage key={file} folder="eda" file={file} title={title} caption={caption} />
        ))}
      </div>
    </>
  );
}
