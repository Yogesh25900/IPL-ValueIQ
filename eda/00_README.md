# Phase 4 - EDA charts

Each PNG here has a matching `.md` file explaining it in plain English.

1. 01_price_distribution     - prices are right-skewed
2. 02_price_log_distribution - log transform fixes the skew (justifies our target)
3. 03_price_by_role          - role affects price
4. 04_price_by_origin        - Indian vs overseas (matters for the fairness audit)
5. 05_price_trend_by_year    - prices shift by year/auction type (supports temporal split)
6. 06_rows_per_year          - our real sample size
7. 07_runs_vs_price          - performance carries real signal
8. 08_correlation_heatmap    - which stats relate most to price (preview of RQ1)

Dataset used: eda_dataset.csv (leakage-safe: prior-season stats only).
