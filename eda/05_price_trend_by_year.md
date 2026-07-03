# 05 - Median price over the years

**What the chart shows:** the median auction price in each year.

**What we see:** prices are not flat across time - they move with the type of
auction (big "mega" auctions vs small "mini" auctions) and with the league's
growing money. Median ranged from about **0.53 cr** to **4.00 cr**.

**Why it matters:** the same player could fetch different amounts in different
years for reasons that have nothing to do with skill. This supports using a
**temporal split** (train on older years, test on the newest) and possibly using
the auction year as context, so the model isn't confused by era-wide price shifts.
