"""
Phase 3 - Step 1: Look at the four auction files before cleaning them.

I am not changing anything here. I just want to SEE the messy bits in each
file so I know exactly how to clean them:
  - what the price column looks like (and its unit)
  - what the roles are called
  - how nationality is written
  - how "unsold" players are marked
Once I know this, I can write the cleaning script with confidence.
"""

import pandas as pd

# where my four auction files live
FILES = {
    "backbone (2013-2022)": r"D:\ipl predict thesis\data\auction_from_start_to_now\IPLPlayerAuctionData.csv",
    "2023":                 r"D:\ipl predict thesis\data\auction_2023\iplauction2023.csv",
    "2024":                 r"D:\ipl predict thesis\data\auction_2024\auction.csv",
    "2025":                 r"D:\ipl predict thesis\data\auction_2025\ipl_2025_auction_players.csv",
}


def main():
    for name, path in FILES.items():
        df = pd.read_csv(path)
        print("=" * 70)
        print(f"FILE: {name}   shape={df.shape}")
        print("columns:", list(df.columns))
        print("\nfirst 3 rows:")
        print(df.head(3).to_string(index=False))

        # print the unique values of any column that looks like role / nationality / status
        for col in df.columns:
            low = col.lower()
            if any(key in low for key in ["role", "style", "type", "nation", "origin", "status"]):
                vals = df[col].dropna().unique()
                print(f"\nunique '{col}' ({len(vals)}): {list(vals)[:15]}")

        # show the price-looking columns so I can see the unit and any '-' markers
        for col in df.columns:
            low = col.lower()
            if any(key in low for key in ["amount", "price", "sold", "paid"]):
                sample = df[col].dropna().unique()[:8]
                print(f"\nprice col '{col}' sample values: {list(sample)}")
        print()


if __name__ == "__main__":
    main()
