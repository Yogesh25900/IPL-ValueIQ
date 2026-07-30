# Phase 8 - Fairness audit summary (Research Question 2)

**Approach:** we AUDIT the model for group bias rather than forcing fairness
constraints, because in the IPL several "demographic" factors (especially overseas
status) are real, rule-based price drivers, not unfair bias.

**Origin:** Indian median signed error -0.8 cr vs Overseas
-1.1 cr. The model reflects the overseas-scarcity premium
that exists in the real auction (only 4 overseas players can play per match).

**Role & career stage:** see charts 02 and 03 - we report where the model is more
or less even-handed so a franchise knows where to trust it.

**Honest conclusion for RQ2:** the model does not invent demographic bias; it
mirrors real, structural features of the IPL market. The responsible use is
transparency (this audit) plus human judgement on marquee/edge cases, NOT pretending
that origin or experience are irrelevant. Key limitation: no true age data, so
career length is an age proxy.

Charts:
  01_bias_by_origin
  02_bias_by_role
  03_bias_by_career_stage
