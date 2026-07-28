# 01 - Fairness by origin (Indian vs Overseas)

**What the chart shows:** the median signed error (predicted minus actual) for
Indian and overseas players. Above zero = the model tends to value the group
higher than the market; below zero = lower.

**The numbers:**
- Indian   (n=139): really sold for avg 5.48 cr, model said 2.25 cr, median signed error -0.8 cr, MAE 3.88 cr.
- Overseas (n=77): really sold for avg 6.65 cr, model said 3.58 cr, median signed error -1.1 cr, MAE 4.16 cr.

**What it means (the heart of RQ2):** the model learned that origin affects price.
This is **not automatically unfair** - in the IPL only four overseas players can
play per match, so overseas talent is genuinely scarce, and the market prices that
scarcity. The honest position is: we surface this effect transparently rather than
hide it, and we do NOT erase origin, because doing so would remove a real, lawful
feature of how the league works. Any large gap in the errors above is what we flag
for discussion, not something we "correct" by force.
