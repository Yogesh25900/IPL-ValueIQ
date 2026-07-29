# 02 - Fairness by role

**What the chart shows:** median signed error for each role (batter, bowler,
all-rounder, wicket-keeper).

**The numbers:**
role  n  mean_actual  mean_pred  median_signed_error  MAE
 ALL 71         5.43       3.13                -0.43 3.50
 BAT 60         7.50       3.44                -1.67 4.95
BOWL 82         5.34       1.92                -0.92 3.82
  WK  3         0.40       0.77                 0.22 0.37

**What it means:** if one role has a much bigger error or a strong one-sided bias,
the model is less reliable for that role and a franchise should lean on it less for
those players. This is useful, practical guidance - it tells the user *where* to
trust the tool.

**Small-sample caution:** role(s) ['WK'] have fewer than 5 test players, so their numbers are not reliable and should not be interpreted.
