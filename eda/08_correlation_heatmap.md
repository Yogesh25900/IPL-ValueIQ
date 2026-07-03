# 08 - Correlation heatmap

**What the chart shows:** how strongly each pair of numbers moves together.
+1 (red) = move together, -1 (blue) = move opposite, 0 = unrelated. The bottom
row/right column (log_price) is the one we care about most.

**What we see:** the features most related to price are **{'career_matches': 0.31, 'career_catches': 0.3, 'career_runs': 0.29}**.
Experience-type stats (matches, seasons, runs) line up most with price. Note that
some features are correlated with EACH OTHER too (e.g. matches and runs) - that's
expected and tree models handle it fine.

**Why it matters:** this is an early preview of Research Question 1 ("which metrics
matter most"). The model + SHAP in Phase 7 will give the rigorous answer, but this
heatmap already tells us performance signal is really there.
