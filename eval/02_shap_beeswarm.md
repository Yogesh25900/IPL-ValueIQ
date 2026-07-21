# 02 - SHAP beeswarm (direction of each effect)

**What the chart shows:** one dot per player per feature. Red = a high value of
that feature, blue = a low value. Dots to the RIGHT push the predicted price UP,
to the LEFT push it DOWN.

**What we see:** for the top features, red dots (high values) sit on the right -
e.g. players with high recent matches/runs get pushed to a higher predicted price.
This confirms the relationships make cricket sense, not just statistical noise.

**Why it matters:** the bar chart (01) says *how much* a feature matters; this
beeswarm says *in which direction* - together they make the model explainable,
which is a core goal of the project.
