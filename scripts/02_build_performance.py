"""
Phase 2 - Step 2: Build the per-player-per-season performance dataset.

Input : data/cricsheet_ipl/all_matches.csv  (295,732 deliveries, 2008-2026)
Output: data/processed/player_season_performance.csv
        -> one row per (player, season_year) with batting, bowling, fielding
           and experience stats.

IMPORTANT design choices (all defensible in the viva):
  * SEASON_YEAR is derived from the match date (start_date), NOT from the
    messy 'season' label ('2007/08', '2020/21' ...). Every IPL season is
    played within a single calendar year, so the match year == the season.
  * Balls faced EXCLUDE wides (a wide is not a ball faced) but INCLUDE
    no-balls (the batter faces and can score off a no-ball).
  * Bowler wickets EXCLUDE run-outs / retired / obstructing (not the
    bowler's wicket). Runs conceded include wides & no-balls but NOT
    byes/leg-byes (those are not charged to the bowler).
  * These are PER-SEASON figures. Leakage-safe "prior form" features are
    built later (Phase 5) by summing seasons strictly before each auction.
"""

import pandas as pd

BALL_BY_BALL = r"D:\ipl predict thesis\data\cricsheet_ipl\all_matches.csv"
OUT_PATH     = r"D:\ipl predict thesis\data\processed\player_season_performance.csv"

# Wicket types that are credited to the BOWLER.
BOWLER_WICKETS = {"caught", "bowled", "lbw", "caught and bowled",
                  "stumped", "hit wicket"}


def load_data():
    """Load deliveries and add a clean integer season_year from the date."""
    df = pd.read_csv(BALL_BY_BALL, low_memory=False)
    df["season_year"] = pd.to_datetime(df["start_date"]).dt.year
    return df


def batting_stats(df):
    """Aggregate batting numbers grouped by (striker, season_year)."""
    b = df.copy()
    # A delivery counts as a 'ball faced' unless it is a wide.
    b["ball_faced"] = (b["wides"].fillna(0) == 0).astype(int)
    b["is_four"]    = (b["runs_off_bat"] == 4).astype(int)
    b["is_six"]     = (b["runs_off_bat"] == 6).astype(int)

    g = b.groupby(["striker", "season_year"])
    out = g.agg(
        runs        =("runs_off_bat", "sum"),
        balls_faced =("ball_faced",   "sum"),
        fours       =("is_four",      "sum"),
        sixes       =("is_six",       "sum"),
    ).reset_index().rename(columns={"striker": "player"})

    # Times dismissed = rows where THIS player is the one out (exclude the
    # 'retired hurt' case, which is not an out). Used for batting average.
    dis = df[(df["player_dismissed"].notna()) &
             (df["wicket_type"] != "retired hurt")]
    dismissals = (dis.groupby(["player_dismissed", "season_year"])
                     .size().reset_index(name="dismissals")
                     .rename(columns={"player_dismissed": "player"}))
    out = out.merge(dismissals, on=["player", "season_year"], how="left")
    out["dismissals"] = out["dismissals"].fillna(0).astype(int)

    # Derived batting metrics (guard against divide-by-zero).
    out["bat_strike_rate"] = (100 * out["runs"] / out["balls_faced"]).where(out["balls_faced"] > 0)
    out["bat_average"]     = (out["runs"] / out["dismissals"]).where(out["dismissals"] > 0)
    out["boundary_pct"]    = (100 * (out["fours"] + out["sixes"]) / out["balls_faced"]).where(out["balls_faced"] > 0)
    return out


def bowling_stats(df):
    """Aggregate bowling numbers grouped by (bowler, season_year)."""
    b = df.copy()
    # A legal ball bowled is neither a wide nor a no-ball.
    b["legal_ball"] = ((b["wides"].fillna(0) == 0) &
                       (b["noballs"].fillna(0) == 0)).astype(int)
    # Runs charged to the bowler: off the bat + wides + no-balls (not byes/lb).
    b["runs_conceded"] = (b["runs_off_bat"] +
                          b["wides"].fillna(0) +
                          b["noballs"].fillna(0))
    # A wicket credited to the bowler.
    b["bowler_wicket"] = ((b["wicket_type"].isin(BOWLER_WICKETS)) &
                          (b["player_dismissed"].notna())).astype(int)
    # A dot ball (no runs of any kind conceded) - a useful pressure metric.
    b["dot_ball"] = ((b["legal_ball"] == 1) &
                     (b["runs_off_bat"] + b["extras"].fillna(0) == 0)).astype(int)

    g = b.groupby(["bowler", "season_year"])
    out = g.agg(
        balls_bowled  =("legal_ball",    "sum"),
        runs_conceded =("runs_conceded", "sum"),
        wickets       =("bowler_wicket", "sum"),
        dot_balls     =("dot_ball",      "sum"),
    ).reset_index().rename(columns={"bowler": "player"})

    overs = out["balls_bowled"] / 6.0
    out["bowl_economy"]     = (out["runs_conceded"] / overs).where(out["balls_bowled"] > 0)
    out["bowl_average"]     = (out["runs_conceded"] / out["wickets"]).where(out["wickets"] > 0)
    out["bowl_strike_rate"] = (out["balls_bowled"] / out["wickets"]).where(out["wickets"] > 0)
    out["dot_ball_pct"]     = (100 * out["dot_balls"] / out["balls_bowled"]).where(out["balls_bowled"] > 0)
    return out


def fielding_stats(df):
    """Count catches, stumpings and run-outs per (player, season_year)."""
    rows = []
    # Outfield/keeper catches: catcher is in a fielder_ column.
    for fcol in ["fielder_1", "fielder_2", "fielder_3"]:
        c = df[(df["wicket_type"] == "caught") & (df[fcol].notna())]
        rows.append(c[[fcol, "season_year"]].rename(columns={fcol: "player"}).assign(catch=1))
    # Caught & bowled: the bowler took the catch.
    cb = df[df["wicket_type"] == "caught and bowled"]
    rows.append(cb[["bowler", "season_year"]].rename(columns={"bowler": "player"}).assign(catch=1))
    catches = (pd.concat(rows).groupby(["player", "season_year"])["catch"]
                 .sum().reset_index(name="catches"))

    # Stumpings (keeper is fielder_1).
    st = df[df["wicket_type"] == "stumped"]
    stumpings = (st.groupby(["fielder_1", "season_year"]).size()
                   .reset_index(name="stumpings").rename(columns={"fielder_1": "player"}))

    # Run-outs (any involved fielder gets credit).
    ro_rows = []
    for fcol in ["fielder_1", "fielder_2", "fielder_3"]:
        r = df[(df["wicket_type"] == "run out") & (df[fcol].notna())]
        ro_rows.append(r[[fcol, "season_year"]].rename(columns={fcol: "player"}).assign(ro=1))
    runouts = (pd.concat(ro_rows).groupby(["player", "season_year"])["ro"]
                 .sum().reset_index(name="run_outs"))

    out = catches.merge(stumpings, on=["player", "season_year"], how="outer")
    out = out.merge(runouts, on=["player", "season_year"], how="outer")
    for col in ["catches", "stumpings", "run_outs"]:
        out[col] = out[col].fillna(0).astype(int)
    return out


def matches_played(df):
    """Distinct matches a player appeared in (batted or bowled)."""
    parts = []
    for col in ["striker", "non_striker", "bowler"]:
        parts.append(df[[col, "season_year", "match_id"]].rename(columns={col: "player"}))
    allp = pd.concat(parts).dropna(subset=["player"])
    return (allp.groupby(["player", "season_year"])["match_id"].nunique()
                .reset_index(name="matches"))


def main():
    import os
    df = load_data()

    bat   = batting_stats(df)
    bowl  = bowling_stats(df)
    field = fielding_stats(df)
    mtch  = matches_played(df)

    # Outer-merge so a player appears even if they only batted OR only bowled.
    out = (mtch
           .merge(bat,   on=["player", "season_year"], how="outer")
           .merge(bowl,  on=["player", "season_year"], how="outer")
           .merge(field, on=["player", "season_year"], how="outer"))

    # Counting columns: missing means zero. Rate columns: leave as NaN.
    count_cols = ["matches", "runs", "balls_faced", "fours", "sixes", "dismissals",
                  "balls_bowled", "runs_conceded", "wickets", "dot_balls",
                  "catches", "stumpings", "run_outs"]
    for c in count_cols:
        if c in out.columns:
            out[c] = out[c].fillna(0).astype(int)

    out = out.sort_values(["player", "season_year"]).reset_index(drop=True)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    out.to_csv(OUT_PATH, index=False)

    # --- verification printout ---
    print("OUTPUT SHAPE          :", out.shape)
    print("UNIQUE PLAYERS        :", out["player"].nunique())
    print("SEASON RANGE          :", out["season_year"].min(), "-", out["season_year"].max())
    print("COLUMNS               :", list(out.columns))
    print("\n=== V Kohli across seasons (batting view) ===")
    print(out[out["player"] == "V Kohli"][
        ["season_year", "matches", "runs", "balls_faced",
         "bat_average", "bat_strike_rate", "sixes"]].round(1).to_string(index=False))
    print("\n=== JJ Bumrah across seasons (bowling view) ===")
    print(out[out["player"] == "JJ Bumrah"][
        ["season_year", "matches", "balls_bowled", "wickets",
         "bowl_economy", "bowl_average"]].round(2).to_string(index=False))
    print("\nSaved ->", OUT_PATH)


if __name__ == "__main__":
    main()
