"""
Phase 2 - Step 1: Explore the Cricsheet ball-by-ball data.

Purpose: before we aggregate deliveries into player-season stats, we must
confirm EXACTLY how Cricsheet encodes wickets, extras and fielding. Getting
these conventions right is what makes the later batting/bowling/fielding
numbers correct (and defensible).

This script only PRINTS facts about the data. It changes nothing.
"""

import pandas as pd

# Path to the combined ball-by-ball file (every IPL delivery, all seasons).
BALL_BY_BALL = r"D:\ipl predict thesis\data\cricsheet_ipl\all_matches.csv"


def main():
    df = pd.read_csv(BALL_BY_BALL)

    print("TOTAL DELIVERIES :", len(df))
    print("SEASONS          :", sorted(df["season"].astype(str).unique()))
    print("COLUMNS          :", list(df.columns))

    # --- 1. How are dismissals encoded? ---
    # 'wicket_type' tells us HOW a batter was out. We need this to (a) credit
    # wickets to bowlers and (b) EXCLUDE run-outs from a bowler's wickets.
    print("\n=== wicket_type value counts ===")
    print(df["wicket_type"].value_counts(dropna=True).to_string())

    # --- 2. How are extras encoded? ---
    # wides / no-balls matter because:
    #   - a wide is NOT a ball faced by the batter and NOT a legal ball bowled
    #   - wides & no-balls DO count as runs conceded by the bowler
    #   - byes & leg-byes do NOT count against the bowler's economy
    print("\n=== extras: how many deliveries have each (nonzero) ===")
    for col in ["extras", "wides", "noballs", "byes", "legbyes", "penalty"]:
        print(f"  {col:8s}: {int((df[col] > 0).sum())} deliveries")

    # --- 3. Example rows so we can see the encoding with our own eyes ---
    print("\n=== sample WIDE delivery ===")
    print(df[df["wides"] > 0]
          .head(1)[["striker", "bowler", "runs_off_bat", "extras", "wides"]]
          .to_string(index=False))

    print("\n=== sample CAUGHT dismissal (note fielder_1) ===")
    print(df[df["wicket_type"] == "caught"]
          .head(2)[["striker", "bowler", "wicket_type",
                    "player_dismissed", "fielder_1"]]
          .to_string(index=False))

    print("\n=== sample RUN OUT (bowler must NOT be credited) ===")
    print(df[df["wicket_type"] == "run out"]
          .head(2)[["striker", "bowler", "wicket_type",
                    "player_dismissed", "fielder_1"]]
          .to_string(index=False))

    # --- 4. Quick sanity check on one famous player ---
    # If our understanding is right, V Kohli should have a large number of
    # deliveries faced as striker across many seasons.
    kohli_balls = (df["striker"] == "V Kohli").sum()
    print(f"\nSANITY: deliveries faced by 'V Kohli' as striker = {kohli_balls}")


if __name__ == "__main__":
    main()
