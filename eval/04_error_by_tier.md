# 04 - Error by price tier

**What the chart shows:** median prediction error for players grouped by how much
they actually cost.

**What we see:** error grows steadily with price. Cheap players (<2 cr) are
predicted within a small margin; the most expensive (>10 cr) are off by a lot.
Tier medians: {'<2 cr': 0.44, '2-5 cr': 1.9, '5-10 cr': 4.65, '>10 cr': 10.91}.

**Why it matters:** this quantifies *where* the model is trustworthy. As a
decision-support tool it is reliable for the large pool of mid/low-priced players
and should be used with caution for marquee names - an honest, useful conclusion.
