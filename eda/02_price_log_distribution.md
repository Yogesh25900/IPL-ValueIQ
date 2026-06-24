# 02 - Prices after a log transform

**What the chart shows:** the same prices, but after taking the natural log.

**What we see:** the lopsided shape from chart 01 becomes a much more even,
bell-like hump. The skewness drops from **2.13** (very skewed)
to **-0.18** (close to balanced).

**Why it matters:** models like linear regression work best when the thing we
predict is roughly balanced like this. So we will train on **log(price)** and
then convert predictions back to crore when we report results. This single chart
justifies the target-variable choice we locked in Phase 0.
