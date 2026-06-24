# 03 - Price by player role

**What the chart shows:** box plots of price for each role - batters (BAT),
bowlers (BOWL), all-rounders (ALL), wicket-keepers (WK). The box is the middle
50% of players; the line inside is the median.

**What we see:** median price by role = {'ALL': 2.0, 'BAT': 2.2, 'BOWL': 1.6, 'WK': 1.1}.
All-rounders typically command a premium because they contribute with both bat
and ball, so one squad slot does two jobs.

**Why it matters:** role clearly affects price, so **role must be a feature** in
the model. It also hints that the model should learn different value patterns for
different roles.
