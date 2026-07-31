# 05 - Ridge coefficients (linear cross-check)

**What the chart shows:** the linear model's coefficients (standardised), green
raises the predicted price, red lowers it.

**What we see:** the linear model leans on broadly the SAME features SHAP flagged
(recent form, experience). When two very different model types agree on what
matters, we can trust the conclusion more.

**Why it matters:** it's a robustness check for RQ1 - the "important features" are
not an artefact of one particular algorithm.
