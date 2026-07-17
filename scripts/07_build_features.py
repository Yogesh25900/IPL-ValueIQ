"""
Phase 5: Build the final modelling table (feature engineering).

For every auction row we attach the player's form BEFORE that auction, using
only seasons strictly earlier than the auction year (this is the leakage rule
from Phase 0 turned into code). We build three kinds of features:

  career_*  : totals/averages over ALL prior seasons (track record)
  recent_*  : stats from the player's LAST played season (current form)
  context   : role, origin, auction year, gap since last played

Target: price_cr, and log_price = ln(price_cr) (we predict the log).

Note: we have NO age data anywhere, so 'career_seasons' is our proxy for
career stage (rookie vs veteran) - used later in the fairness audit.

Input : data/processed/auction_matched.csv  +  player_season_performance.csv
Output: data/processed/model_data.csv
"""

import numpy as np
import pandas as pd

AUCTION = r"D:\ipl predict thesis\data\processed\auction_matched.csv"
PERF    = r"D:\ipl predict thesis\data\processed\player_season_performance.csv"
OUT     = r"D:\ipl predict thesis\data\processed\model_data.csv"


def safe_div(a, b):
    """divide but return NaN instead of crashing when bottom is 0."""
    return a / b if b and b > 0 else np.nan


def main():
    auction = pd.read_csv(AUCTION)
    perf = pd.read_csv(PERF)

    # keep rows we actually matched to a player (strong + review; drop 'none')
    auction = auction[auction["cricsheet_name"].notna()].copy()

    rows = []
    for _, a in auction.iterrows():
        # this player's seasons BEFORE the auction year
        prior = perf[(perf["player"] == a["cricsheet_name"]) &
                     (perf["season_year"] < a["year"])]
        if len(prior) == 0:
            continue                              # no track record -> skip (Phase 0)

        # ---- career totals over all prior seasons ----
        runs   = prior["runs"].sum()
        balls  = prior["balls_faced"].sum()
        outs   = prior["dismissals"].sum()
        fours  = prior["fours"].sum()
        sixes  = prior["sixes"].sum()
        wkts   = prior["wickets"].sum()
        bb     = prior["balls_bowled"].sum()
        rc     = prior["runs_conceded"].sum()
        dots   = prior["dot_balls"].sum()

        # ---- the player's last played season (recent form) ----
        last = prior.sort_values("season_year").iloc[-1]
        last_year = int(last["season_year"])

        rows.append({
            # ----- identifiers (not used as features) -----
            "player":          a["player"],
            "cricsheet_name":  a["cricsheet_name"],
            "year":            int(a["year"]),
            "match_type":      a["match_type"],

            # ----- target -----
            "price_cr":        a["price_cr"],
            "log_price":       np.log(a["price_cr"]),

            # ----- context features -----
            "role":            a["role"],
            "origin":          a["origin"],
            "seasons_since_last": int(a["year"]) - last_year,

            # ----- career (track record) features -----
            "career_seasons":  prior["season_year"].nunique(),
            "career_matches":  int(prior["matches"].sum()),
            "career_runs":     int(runs),
            "career_bat_avg":  safe_div(runs, outs),
            "career_bat_sr":   safe_div(100 * runs, balls),
            "career_boundary_pct": safe_div(100 * (fours + sixes), balls),
            "career_wickets":  int(wkts),
            "career_bowl_econ": safe_div(6 * rc, bb),
            "career_bowl_avg": safe_div(rc, wkts),
            "career_dot_pct":  safe_div(100 * dots, bb),
            "career_catches":  int(prior["catches"].sum()),
            "career_field_dismissals": int(prior["catches"].sum() +
                                          prior["stumpings"].sum() +
                                          prior["run_outs"].sum()),

            # ----- recent form (last played season) features -----
            "recent_matches":  int(last["matches"]),
            "recent_runs":     int(last["runs"]),
            "recent_bat_sr":   last["bat_strike_rate"],
            "recent_wickets":  int(last["wickets"]),
            "recent_econ":     last["bowl_economy"],
        })

    df = pd.DataFrame(rows).sort_values(["year", "player"]).reset_index(drop=True)
    df.to_csv(OUT, index=False)

    # ----- verification -----
    feature_cols = [c for c in df.columns if c not in
                    ["player", "cricsheet_name", "year", "match_type", "price_cr", "log_price"]]
    print("MODEL DATA shape :", df.shape)
    print("rows (auctions)  :", len(df))
    print("feature columns  :", len(feature_cols))
    print("\nfeatures:", feature_cols)

    print("\nmissing values per feature (NaN = stat not applicable, e.g. a batter has no economy):")
    miss = df[feature_cols].isna().sum()
    print(miss[miss > 0].to_string() if (miss > 0).any() else "  none")

    print("\nrows per auction year:")
    print(df["year"].value_counts().sort_index().to_string())

    print("\nsample - Virat Kohli rows (note features use only PRIOR seasons):")
    cols = ["year", "career_seasons", "career_matches", "career_runs",
            "career_bat_avg", "recent_runs", "price_cr"]
    print(df[df["player"] == "Virat Kohli"][cols].round(1).to_string(index=False))

    print("\ncorrelation of each numeric feature with log_price (quick sanity):")
    num = df[feature_cols].select_dtypes("number")
    print(num.corrwith(df["log_price"]).sort_values(ascending=False).round(2).to_string())

    print("\nSaved ->", OUT)


if __name__ == "__main__":
    main()
