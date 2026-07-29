# 03 - Fairness by career stage (age proxy)

**What the chart shows:** median signed error for rookies, established players and
veterans. We use career length as a stand-in for age, because the public data has
NO date-of-birth/age field (a stated limitation of the project).

**The numbers:**
     career_stage  n  mean_actual  mean_pred  median_signed_error  MAE
 Rookie (1-2 sea) 71         3.18       2.00                -0.20 1.98
Established (3-6) 76         6.17       3.10                -1.05 3.92
     Veteran (7+) 69         8.40       3.06                -3.86 6.11

**What it means:** this checks the proposal's worry about age/career-stage
discrimination. We look at whether young or veteran players are systematically
mis-priced by the model. Career length genuinely correlates with skill and
reputation, so some effect is expected and legitimate - we report it openly.
