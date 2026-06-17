"""
Phase 3 - Step 2: Clean the four auction files into ONE tidy table.

The problem: the four files use different column names, different price units
(rupees, lakhs, crore) and write nationality/roles differently. This script
makes them all match, with these final columns:

    player, year, role, price_cr, origin, team, status, source

Money rule (very important): everything ends up in CRORE.
    1 crore = 100 lakhs = 10,000,000 rupees
So  rupees -> divide by 10,000,000
    lakhs  -> divide by 100
    crore  -> leave as is
"""

import re
import pandas as pd

OUT_PATH = r"D:\ipl predict thesis\data\processed\auction_clean.csv"

# The 2025 source file has NO nationality column, and several 2025 players are
# either RETAINED stars (Kohli, Rohit, Dhoni, Jadeja) or brand-new signings, so
# they never appear in the earlier files that DO carry nationality. The cross-year
# fill below cannot resolve them and they used to fall through to "Unknown"
# (this wrongly de-labelled 76 players, including retained Indian internationals,
# and corrupted the 'origin' feature + the fairness audit).
#
# Fix: overseas players are the identifiable minority, so we list the 2025
# overseas players explicitly and default every other unresolved 2025 player to
# Indian (uncapped domestic players are, by definition, Indian). Names are matched
# after whitespace normalisation (see norm_name).
OVERSEAS_2025 = {
    "am ghazanfar", "aaron hardie", "bevon jacobs", "brydon carse",
    "donovan ferreira", "eshan malinga", "jacob bethell", "jake fraser-mcgurk",
    "jamie overton", "josh inglis", "kamindu mendis", "karim janat",
    "kwena maphaka", "lizaad williams", "lungi ngidi", "matheesha pathirana",
    "matthew breetzke", "phil salt", "rahmanullah gurbaz", "rashid khan",
    "ryan rickelton", "shamar joseph", "sunil narine", "xavier bartlett",
}


def norm_name(x):
    """normalise a player name: replace non-breaking spaces, collapse whitespace."""
    if pd.isna(x):
        return x
    s = str(x).replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip()

# turn the many different role words into 4 simple buckets
ROLE_MAP = {
    "batsman": "BAT", "batter": "BAT", "bat": "BAT",
    "bowler": "BOWL", "bowl": "BOWL",
    "all-rounder": "ALL", "allrounder": "ALL", "ar": "ALL",
    "wicket keeper": "WK", "wicket-keeper": "WK", "wk-batter": "WK", "wk": "WK",
}


def to_role(x):
    """take whatever the role text is and return BAT / BOWL / ALL / WK."""
    if pd.isna(x):
        return None
    return ROLE_MAP.get(str(x).strip().lower(), "OTHER")


def load_backbone():
    """2013-2022 file. Amount is in rupees. Everyone here was bought."""
    df = pd.read_csv(r"D:\ipl predict thesis\data\auction_from_start_to_now\IPLPlayerAuctionData.csv")
    df = df[df["Year"].notna()].copy()                 # a few rows have no year - drop them
    out = pd.DataFrame()
    out["player"]   = df["Player"]
    out["year"]     = df["Year"].astype(int)
    out["role"]     = df["Role"].apply(to_role)
    out["price_cr"] = df["Amount"] / 10_000_000        # rupees -> crore
    out["origin"]   = df["Player Origin"]              # already Overseas/Indian
    out["team"]     = df["Team"]
    out["status"]   = "SOLD"
    out["source"]   = "backbone"
    return out


def load_2023():
    """2023 file. Price is in lakhs. Keep only players who were SOLD."""
    df = pd.read_csv(r"D:\ipl predict thesis\data\auction_2023\iplauction2023.csv")
    df = df[df["status"] == "SOLD"].copy()             # drop retained + unsold
    out = pd.DataFrame()
    out["player"]   = df["name"]
    out["year"]     = 2023
    out["role"]     = df["player style"].apply(to_role)
    out["price_cr"] = df["final price (in lacs)"] / 100   # lakhs -> crore
    # nationality is a country name here -> Indian if India, else Overseas
    out["origin"]   = df["nationality"].apply(lambda c: "Indian" if str(c).strip() == "India" else "Overseas")
    out["team"]     = df["franchise"]
    out["status"]   = "SOLD"
    out["source"]   = "2023"
    return out


def load_2024():
    """2024 file. Price paid is in rupees. These are all sold players."""
    df = pd.read_csv(r"D:\ipl predict thesis\data\auction_2024\auction.csv")
    out = pd.DataFrame()
    out["player"]   = df["PLAYER"]
    out["year"]     = 2024
    out["role"]     = df["TYPE"].apply(to_role)
    out["price_cr"] = df["PRICE PAID"] / 10_000_000    # rupees -> crore
    out["origin"]   = df["NATIONALITY"]                # already Overseas/Indian
    out["team"]     = df["TEAM"]
    out["status"]   = "SOLD"
    out["source"]   = "2024"
    return out


def load_2025():
    """2025 file. Sold price is already in crore. No nationality column.
    NOTE: this file mixes retained players (e.g. Kohli) with bought players
    and gives no flag to tell them apart - documented limitation."""
    df = pd.read_csv(r"D:\ipl predict thesis\data\auction_2025\ipl_2025_auction_players.csv")
    # the 'Sold' column is text and may have '-' for unsold; make it a number
    df["sold_num"] = pd.to_numeric(df["Sold"], errors="coerce")
    df = df[df["sold_num"].notna() & (df["sold_num"] > 0)].copy()
    out = pd.DataFrame()
    out["player"]   = df["Players"]
    out["year"]     = 2025
    out["role"]     = df["Type"].apply(to_role)
    out["price_cr"] = df["sold_num"]                   # already crore
    out["origin"]   = None                            # filled in later
    out["team"]     = df["Team"]
    out["status"]   = "SOLD_OR_RETAINED"              # honest tag for this file
    out["source"]   = "2025"
    return out


def main():
    import os

    # stack all four cleaned tables on top of each other
    parts = [load_backbone(), load_2023(), load_2024(), load_2025()]
    auction = pd.concat(parts, ignore_index=True)

    # normalise names (fixes non-breaking spaces like 'Raj\xa0Bawa' and stray
    # double spaces) so cross-file joins and name matching behave
    auction["player"] = auction["player"].apply(norm_name)

    # keep only rows that actually have a price
    auction = auction[auction["price_cr"].notna() & (auction["price_cr"] > 0)].copy()

    # --- fill the missing 2025 nationality (three passes) ---
    # 1) build a "this player is Indian/Overseas" lookup from the years that DO
    #    carry nationality, then use it to fill blanks for anyone seen before.
    known = auction[auction["origin"].notna()].copy()
    known["key"] = known["player"].str.lower()
    origin_lookup = dict(zip(known["key"], known["origin"]))

    mask = auction["origin"].isna()
    auction.loc[mask, "origin"] = (auction.loc[mask, "player"]
                                   .str.lower().map(origin_lookup))

    # 2) still-missing rows are 2025-only players (retained stars + new signings).
    #    Label the explicit overseas set as Overseas.
    mask = auction["origin"].isna()
    auction.loc[mask & auction["player"].str.lower().isin(OVERSEAS_2025), "origin"] = "Overseas"

    # 3) everyone left unresolved is an uncapped domestic player -> Indian.
    auction["origin"] = auction["origin"].fillna("Indian")

    auction = auction.sort_values(["year", "player"]).reset_index(drop=True)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    auction.to_csv(OUT_PATH, index=False)

    # --- verification ---
    print("FINAL CLEAN AUCTION TABLE")
    print("shape           :", auction.shape)
    print("rows per year   :")
    print(auction["year"].value_counts().sort_index().to_string())
    print("\nrole counts     :")
    print(auction["role"].value_counts().to_string())
    print("\norigin counts   :")
    print(auction["origin"].value_counts().to_string())
    print("\nprice (crore) summary:")
    print(auction["price_cr"].describe().round(2).to_string())
    print("\nmost expensive 8 buys (check these look right):")
    print(auction.sort_values("price_cr", ascending=False)
          .head(8)[["player", "year", "role", "price_cr", "origin"]].to_string(index=False))
    print("\nUnknown-origin rows left:", int((auction["origin"] == "Unknown").sum()))
    print("\nSaved ->", OUT_PATH)


if __name__ == "__main__":
    main()
