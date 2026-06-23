# 01 - How auction prices are spread

**What the chart shows:** a histogram of what players actually sold for, in crore.

**What we see:** the bars pile up hard on the left and trail off to the right.
- Median price is **2.00 cr** but the mean is **3.52 cr** (mean > median = a long right tail).
- **49%** of players went for under 2 cr, while a few stars go all the way up to **27 cr**.

**Why it matters:** this is a classic *right-skewed* distribution. If we feed raw
prices to a model, those few huge prices dominate everything and the model
ignores the many cheaper players. This is the evidence for our Phase 0 decision
to predict **log(price)** instead of raw price - see chart 02.
