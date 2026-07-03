# 06 - How much usable data we have per year

**What the chart shows:** number of auction rows per year that survived our
filters (matched name + has prior IPL history).

**What we see:** we end up with **832 usable player rows** in total, spread
across 13 years. Mega-auction years (more players go under the
hammer) naturally have taller bars.

**Why it matters:** this is our real working sample size. A few thousand rows is
plenty for tree-based models (Random Forest, XGBoost) but thin for deep learning -
another reason Phase 0 chose ensembles over neural networks.
