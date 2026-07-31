# 03 - Predicted vs actual price

**What the chart shows:** each dot is a test-set player. x = what they really sold
for, y = what the model predicted. The dashed line is perfect prediction.

**What we see:** cheaper players sit close to the line (good predictions), but the
expensive players (far right) fall well BELOW the line - the model under-prices the
big stars. Overall test MAE = **3.98 cr**.

**Why it matters:** it visually confirms the central finding - the model handles
the broad market but cannot predict the bidding-war premium on star players,
because that premium isn't in the performance data.
