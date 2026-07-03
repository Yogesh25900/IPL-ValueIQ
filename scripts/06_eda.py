"""
Phase 4: Exploratory Data Analysis (EDA).

Goal: really LOOK at the data before building features/models. For every
chart I save:
    eda/<name>.png   -> the picture
    eda/<name>.md    -> a plain-English note: what it shows + why it matters

To explore how performance relates to price, I join each auction row to that
player's PRIOR-season career stats (seasons strictly BEFORE the auction year).
This keeps EDA leakage-safe and previews the Phase 5 feature logic. Rows with
no prior IPL history are dropped (Phase 0 said we only model players who have
a track record).
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")               # save files, no pop-up window
import matplotlib.pyplot as plt

AUCTION = r"D:\ipl predict thesis\data\processed\auction_matched.csv"
PERF    = r"D:\ipl predict thesis\data\processed\player_season_performance.csv"
EDA_DIR = r"D:\ipl predict thesis\eda"


def write_md(name, text):
    with open(os.path.join(EDA_DIR, name + ".md"), "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")


def build_eda_dataset():
    """Join each auction row to the player's career stats from PRIOR seasons."""
    auction = pd.read_csv(AUCTION)
    perf = pd.read_csv(PERF)

    # keep only rows we actually matched to a performance player
    auction = auction[auction["cricsheet_name"].notna()].copy()

    rows = []
    for _, r in auction.iterrows():
        prior = perf[(perf["player"] == r["cricsheet_name"]) &
                     (perf["season_year"] < r["year"])]
        if len(prior) == 0:
            continue                                  # no track record -> skip
        runs   = prior["runs"].sum()
        balls  = prior["balls_faced"].sum()
        outs   = prior["dismissals"].sum()
        rc     = prior["runs_conceded"].sum()
        bb     = prior["balls_bowled"].sum()
        rows.append({
            "player":          r["player"],
            "year":            r["year"],
            "role":            r["role"],
            "origin":          r["origin"],
            "price_cr":        r["price_cr"],
            "career_seasons":  prior["season_year"].nunique(),
            "career_matches":  prior["matches"].sum(),
            "career_runs":     runs,
            "career_wickets":  prior["wickets"].sum(),
            "career_catches":  prior["catches"].sum(),
            "career_bat_avg":  runs / outs if outs > 0 else np.nan,
            "career_bat_sr":   100 * runs / balls if balls > 0 else np.nan,
            "career_bowl_econ": 6 * rc / bb if bb > 0 else np.nan,
        })
    df = pd.DataFrame(rows)
    df["log_price"] = np.log(df["price_cr"])
    return df


def main():
    os.makedirs(EDA_DIR, exist_ok=True)
    df = build_eda_dataset()
    print("EDA dataset shape:", df.shape)
    df.to_csv(os.path.join(EDA_DIR, "eda_dataset.csv"), index=False)

    # ---------- 1. price distribution (raw) ----------
    plt.figure(figsize=(8, 5))
    plt.hist(df["price_cr"], bins=40, color="#4C72B0", edgecolor="white")
    plt.xlabel("Auction price (crore)"); plt.ylabel("Number of players")
    plt.title("How auction prices are spread")
    plt.tight_layout(); plt.savefig(os.path.join(EDA_DIR, "01_price_distribution.png"), dpi=120); plt.close()
    pct_cheap = 100 * (df["price_cr"] < 2).mean()
    write_md("01_price_distribution", f"""
# 01 - How auction prices are spread

**What the chart shows:** a histogram of what players actually sold for, in crore.

**What we see:** the bars pile up hard on the left and trail off to the right.
- Median price is **{df['price_cr'].median():.2f} cr** but the mean is **{df['price_cr'].mean():.2f} cr** (mean > median = a long right tail).
- **{pct_cheap:.0f}%** of players went for under 2 cr, while a few stars go all the way up to **{df['price_cr'].max():.0f} cr**.

**Why it matters:** this is a classic *right-skewed* distribution. If we feed raw
prices to a model, those few huge prices dominate everything and the model
ignores the many cheaper players. This is the evidence for our Phase 0 decision
to predict **log(price)** instead of raw price - see chart 02.
""")

    # ---------- 2. price distribution (log) ----------
    plt.figure(figsize=(8, 5))
    plt.hist(df["log_price"], bins=40, color="#55A868", edgecolor="white")
    plt.xlabel("log(price)"); plt.ylabel("Number of players")
    plt.title("Prices look much more balanced after a log transform")
    plt.tight_layout(); plt.savefig(os.path.join(EDA_DIR, "02_price_log_distribution.png"), dpi=120); plt.close()
    write_md("02_price_log_distribution", f"""
# 02 - Prices after a log transform

**What the chart shows:** the same prices, but after taking the natural log.

**What we see:** the lopsided shape from chart 01 becomes a much more even,
bell-like hump. The skewness drops from **{df['price_cr'].skew():.2f}** (very skewed)
to **{df['log_price'].skew():.2f}** (close to balanced).

**Why it matters:** models like linear regression work best when the thing we
predict is roughly balanced like this. So we will train on **log(price)** and
then convert predictions back to crore when we report results. This single chart
justifies the target-variable choice we locked in Phase 0.
""")

    # ---------- 3. price by role ----------
    roles = ["BAT", "BOWL", "ALL", "WK"]
    data = [df[df["role"] == r]["price_cr"].dropna() for r in roles]
    plt.figure(figsize=(8, 5))
    plt.boxplot(data, labels=roles, showfliers=False)
    plt.ylabel("Auction price (crore)"); plt.title("Price by player role")
    plt.tight_layout(); plt.savefig(os.path.join(EDA_DIR, "03_price_by_role.png"), dpi=120); plt.close()
    med_by_role = df.groupby("role")["price_cr"].median().round(2).to_dict()
    write_md("03_price_by_role", f"""
# 03 - Price by player role

**What the chart shows:** box plots of price for each role - batters (BAT),
bowlers (BOWL), all-rounders (ALL), wicket-keepers (WK). The box is the middle
50% of players; the line inside is the median.

**What we see:** median price by role = {med_by_role}.
All-rounders typically command a premium because they contribute with both bat
and ball, so one squad slot does two jobs.

**Why it matters:** role clearly affects price, so **role must be a feature** in
the model. It also hints that the model should learn different value patterns for
different roles.
""")

    # ---------- 4. price by origin ----------
    od = df[df["origin"].isin(["Indian", "Overseas"])]
    data = [od[od["origin"] == o]["price_cr"].dropna() for o in ["Indian", "Overseas"]]
    plt.figure(figsize=(7, 5))
    plt.boxplot(data, labels=["Indian", "Overseas"], showfliers=False)
    plt.ylabel("Auction price (crore)"); plt.title("Price: Indian vs Overseas players")
    plt.tight_layout(); plt.savefig(os.path.join(EDA_DIR, "04_price_by_origin.png"), dpi=120); plt.close()
    med_ind = od[od["origin"] == "Indian"]["price_cr"].median()
    med_ovs = od[od["origin"] == "Overseas"]["price_cr"].median()
    write_md("04_price_by_origin", f"""
# 04 - Price: Indian vs Overseas players

**What the chart shows:** box plots comparing prices of Indian and overseas players.

**What we see:** median price is **{med_ind:.2f} cr** (Indian) vs **{med_ovs:.2f} cr** (overseas).

**Why it matters - and this is important for Research Question 2 (fairness):**
in the IPL only four overseas players can play per match, so overseas talent is
scarce and that scarcity is a *real, rule-based* reason for any price gap. So we
will treat origin as a legitimate feature, and in Phase 8 we will *audit* whether
the model treats groups fairly - rather than pretending origin shouldn't matter.
""")

    # ---------- 5. price trend over years ----------
    trend = df.groupby("year")["price_cr"].median()
    plt.figure(figsize=(9, 5))
    plt.plot(trend.index, trend.values, marker="o", color="#C44E52")
    plt.xlabel("Auction year"); plt.ylabel("Median price (crore)")
    plt.title("Median auction price over the years")
    plt.tight_layout(); plt.savefig(os.path.join(EDA_DIR, "05_price_trend_by_year.png"), dpi=120); plt.close()
    write_md("05_price_trend_by_year", f"""
# 05 - Median price over the years

**What the chart shows:** the median auction price in each year.

**What we see:** prices are not flat across time - they move with the type of
auction (big "mega" auctions vs small "mini" auctions) and with the league's
growing money. Median ranged from about **{trend.min():.2f} cr** to **{trend.max():.2f} cr**.

**Why it matters:** the same player could fetch different amounts in different
years for reasons that have nothing to do with skill. This supports using a
**temporal split** (train on older years, test on the newest) and possibly using
the auction year as context, so the model isn't confused by era-wide price shifts.
""")

    # ---------- 6. rows per year (data volume) ----------
    counts = df["year"].value_counts().sort_index()
    plt.figure(figsize=(9, 5))
    plt.bar(counts.index, counts.values, color="#8172B3")
    plt.xlabel("Auction year"); plt.ylabel("Players (with prior history)")
    plt.title("How much usable data we have per year")
    plt.tight_layout(); plt.savefig(os.path.join(EDA_DIR, "06_rows_per_year.png"), dpi=120); plt.close()
    write_md("06_rows_per_year", f"""
# 06 - How much usable data we have per year

**What the chart shows:** number of auction rows per year that survived our
filters (matched name + has prior IPL history).

**What we see:** we end up with **{len(df)} usable player rows** in total, spread
across {df['year'].nunique()} years. Mega-auction years (more players go under the
hammer) naturally have taller bars.

**Why it matters:** this is our real working sample size. A few thousand rows is
plenty for tree-based models (Random Forest, XGBoost) but thin for deep learning -
another reason Phase 0 chose ensembles over neural networks.
""")

    # ---------- 7. career runs vs price ----------
    plt.figure(figsize=(8, 5))
    plt.scatter(df["career_runs"], df["price_cr"], alpha=0.4, s=18, color="#4C72B0")
    plt.xlabel("Career runs before the auction"); plt.ylabel("Auction price (crore)")
    plt.title("More career runs tend to mean a higher price")
    plt.tight_layout(); plt.savefig(os.path.join(EDA_DIR, "07_runs_vs_price.png"), dpi=120); plt.close()
    corr_runs = df["career_runs"].corr(df["log_price"])
    write_md("07_runs_vs_price", f"""
# 07 - Career runs vs price

**What the chart shows:** each dot is a player; x = runs scored before the
auction, y = price paid.

**What we see:** an upward cloud - players with more career runs generally cost
more. The correlation between career runs and log(price) is **{corr_runs:.2f}**.
But the cloud is wide: lots of low-run players still got decent money (bowlers,
youngsters, hype), so runs alone do **not** decide price.

**Why it matters:** it confirms performance carries real signal (good - our whole
project depends on this) while also showing why a single stat isn't enough and we
need a multi-feature model.
""")

    # ---------- 8. correlation heatmap ----------
    feats = ["career_matches", "career_runs", "career_bat_avg", "career_bat_sr",
             "career_wickets", "career_bowl_econ", "career_catches",
             "career_seasons", "log_price"]
    corr = df[feats].corr()
    plt.figure(figsize=(9, 7))
    im = plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    plt.colorbar(im, fraction=0.046, pad=0.04)
    plt.xticks(range(len(feats)), feats, rotation=45, ha="right")
    plt.yticks(range(len(feats)), feats)
    for i in range(len(feats)):
        for j in range(len(feats)):
            plt.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=7)
    plt.title("How features relate to each other and to price")
    plt.tight_layout(); plt.savefig(os.path.join(EDA_DIR, "08_correlation_heatmap.png"), dpi=120); plt.close()
    price_corr = corr["log_price"].drop("log_price").sort_values(ascending=False)
    top = price_corr.head(3).round(2).to_dict()
    write_md("08_correlation_heatmap", f"""
# 08 - Correlation heatmap

**What the chart shows:** how strongly each pair of numbers moves together.
+1 (red) = move together, -1 (blue) = move opposite, 0 = unrelated. The bottom
row/right column (log_price) is the one we care about most.

**What we see:** the features most related to price are **{top}**.
Experience-type stats (matches, seasons, runs) line up most with price. Note that
some features are correlated with EACH OTHER too (e.g. matches and runs) - that's
expected and tree models handle it fine.

**Why it matters:** this is an early preview of Research Question 1 ("which metrics
matter most"). The model + SHAP in Phase 7 will give the rigorous answer, but this
heatmap already tells us performance signal is really there.
""")

    # ---------- a small index file ----------
    write_md("00_README", """
# Phase 4 - EDA charts

Each PNG here has a matching `.md` file explaining it in plain English.

1. 01_price_distribution     - prices are right-skewed
2. 02_price_log_distribution - log transform fixes the skew (justifies our target)
3. 03_price_by_role          - role affects price
4. 04_price_by_origin        - Indian vs overseas (matters for the fairness audit)
5. 05_price_trend_by_year    - prices shift by year/auction type (supports temporal split)
6. 06_rows_per_year          - our real sample size
7. 07_runs_vs_price          - performance carries real signal
8. 08_correlation_heatmap    - which stats relate most to price (preview of RQ1)

Dataset used: eda_dataset.csv (leakage-safe: prior-season stats only).
""")

    print("Saved", len([f for f in os.listdir(EDA_DIR) if f.endswith('.png')]), "charts +",
          len([f for f in os.listdir(EDA_DIR) if f.endswith('.md')]), "explanation files to", EDA_DIR)


if __name__ == "__main__":
    main()
