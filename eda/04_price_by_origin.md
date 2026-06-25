# 04 - Price: Indian vs Overseas players

**What the chart shows:** box plots comparing prices of Indian and overseas players.

**What we see:** median price is **1.10 cr** (Indian) vs **2.40 cr** (overseas).

**Why it matters - and this is important for Research Question 2 (fairness):**
in the IPL only four overseas players can play per match, so overseas talent is
scarce and that scarcity is a *real, rule-based* reason for any price gap. So we
will treat origin as a legitimate feature, and in Phase 8 we will *audit* whether
the model treats groups fairly - rather than pretending origin shouldn't matter.
