"""
Phase 3 - Step 3 (v3): Match auction names to Cricsheet performance names.

The matching rules, in plain English (after learning from two earlier tries):

  Compare an auction name to cricsheet players with the SAME surname.
  Work out each name's "initial signature":
      "Virat Kohli"        -> "v"      (first letter of the first name)
      "Rudra Pratap Singh" -> "rp"     (first letter of each given name)
      "MS Dhoni"           -> "ms"     (the auction name is already initials)
      "KL Rahul"           -> "kl"
  Cricsheet side, the first token can be initials ("RG", "JJ") or a full
  name ("Kuldeep"); handle both.

  Accept a match as TRUSTED ("strong") when:
    * the full first names are very similar (e.g. Kuldeep ~ Kuldeep), OR
    * the initial signatures match exactly and are 2+ letters (ms == ms), OR
    * this is the ONLY cricsheet player with that surname + first initial
      (then even a single initial like Bumrah->JJ Bumrah is safe).

  Otherwise -> "review" (I keep my best guess but flag it for a manual look),
  and if no surname+first-initial match exists at all -> "none" (drop later).
"""

import difflib
import pandas as pd

AUCTION_CLEAN = r"D:\ipl predict thesis\data\processed\auction_clean.csv"
PERFORMANCE   = r"D:\ipl predict thesis\data\processed\player_season_performance.csv"
OUT_PATH      = r"D:\ipl predict thesis\data\processed\auction_matched.csv"
REVIEW_PATH   = r"D:\ipl predict thesis\data\processed\name_review.csv"


def parts(name):
    return str(name).replace(".", " ").split()


def surname(name):
    return parts(name)[-1].lower()


def is_initials_token(tok):
    """'V', 'RG', 'MS' are initials; 'Kuldeep' is a real name."""
    return tok.isupper() and len(tok) <= 3


def signature(name):
    """initial signature of the given (non-surname) parts."""
    given = parts(name)[:-1] if len(parts(name)) > 1 else parts(name)
    sig = ""
    for t in given:
        sig += t.lower() if is_initials_token(t) else t[0].lower()
    return sig


def first_full_name(name):
    """the first given token as a word (or '' if it's just initials)."""
    given = parts(name)[:-1] if len(parts(name)) > 1 else parts(name)
    tok = given[0]
    return "" if is_initials_token(tok) else tok.lower()


def main():
    auction = pd.read_csv(AUCTION_CLEAN)
    perf = pd.read_csv(PERFORMANCE)
    games = perf.groupby("player")["matches"].sum().to_dict()

    perf_by_surname = {}
    for p in perf["player"].dropna().unique():
        perf_by_surname.setdefault(surname(p), []).append(p)

    names, types = [], []
    for ap in auction["player"]:
        aud_sig = signature(ap)
        aud_first = first_full_name(ap)
        cands = perf_by_surname.get(surname(ap), [])
        # only keep candidates whose first initial agrees
        cands = [c for c in cands if aud_sig and signature(c)[:1] == aud_sig[:1]]

        if not cands:
            names.append(None); types.append("none")
            continue

        # 1) try a full first-name similarity match (best when cricsheet has full names)
        best_name, best_ratio = None, 0.0
        for c in cands:
            cf = first_full_name(c)
            if aud_first and cf:
                r = difflib.SequenceMatcher(None, aud_first, cf).ratio()
                if r > best_ratio:
                    best_ratio, best_name = r, c
        if best_ratio >= 0.9:
            names.append(best_name); types.append("strong"); continue

        # 2) exact initial signature with 2+ letters (ms==ms, kl==kl, rp==rp)
        exact = [c for c in cands if signature(c) == aud_sig and len(aud_sig) >= 2]
        if exact:
            names.append(max(exact, key=lambda n: games.get(n, 0))); types.append("strong"); continue

        # 3) only one player with this surname + first initial -> safe
        if len(cands) == 1:
            names.append(cands[0]); types.append("strong"); continue

        # 4) otherwise unsure -> best guess (most-played) but flag for review
        names.append(max(cands, key=lambda n: games.get(n, 0))); types.append("review")

    auction["cricsheet_name"] = names
    auction["match_type"] = types
    auction.to_csv(OUT_PATH, index=False)

    review = auction[auction["match_type"] == "review"][
        ["player", "cricsheet_name", "year", "price_cr"]]
    review.to_csv(REVIEW_PATH, index=False)

    # --- verification ---
    print("MATCH RESULTS")
    print(auction["match_type"].value_counts().to_string())
    strong = (auction["match_type"] == "strong").sum()
    print(f"\ntrusted (strong) : {strong} / {len(auction)} ({100*strong/len(auction):.1f}%)")
    print(f"need review      : {(auction['match_type']=='review').sum()}")
    print(f"no match (drop)  : {(auction['match_type']=='none').sum()}")

    print("\n--- famous players (should all be strong & correct) ---")
    for name in ["Virat Kohli", "Rohit Sharma", "Jasprit Bumrah", "MS Dhoni",
                 "Rishabh Pant", "Pat Cummins", "Ravindra Jadeja", "KL Rahul",
                 "Hardik Pandya", "Suryakumar Yadav"]:
        row = auction[auction["player"] == name].head(1)
        if len(row):
            print(f"  {name:18s} -> {str(row['cricsheet_name'].iloc[0]):16s} ({row['match_type'].iloc[0]})")

    print("\n--- the earlier WRONG ones (should be review/none now, not silently wrong) ---")
    for name in ["Pankaj Singh", "Anureet Singh", "Ankit Nagendra Sharma"]:
        row = auction[auction["player"] == name].head(1)
        if len(row):
            print(f"  {name:22s} -> {str(row['cricsheet_name'].iloc[0]):16s} ({row['match_type'].iloc[0]})")

    print("\nSaved ->", OUT_PATH)
    print("Review file ->", REVIEW_PATH)


if __name__ == "__main__":
    main()
