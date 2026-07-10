"""
Step before the dashboard: train the final model and save it as a bundle the
Flask API can load.

We save the FULL sklearn pipeline (preprocessing + XGBoost) so the API can take
a plain dictionary of a player's features and get a price straight back. We also
save the smearing factor (to undo the log) and the feature lists + test metrics.
"""

import os
import json
import numpy as np
import pandas as pd
import joblib

from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor

DATA   = r"D:\ipl predict thesis\data\processed\model_data.csv"
MODELS = r"D:\ipl predict thesis\models"

CATEGORICAL = ["role", "origin"]
NUMERIC = ["seasons_since_last", "career_seasons", "career_matches", "career_runs",
           "career_bat_avg", "career_bat_sr", "career_boundary_pct", "career_wickets",
           "career_bowl_econ", "career_bowl_avg", "career_dot_pct", "career_catches",
           "career_field_dismissals", "recent_matches", "recent_runs", "recent_bat_sr",
           "recent_wickets", "recent_econ"]
FEATURES = NUMERIC + CATEGORICAL


def main():
    os.makedirs(MODELS, exist_ok=True)
    df = pd.read_csv(DATA)
    train = df[df["year"] <= 2023]
    test  = df[df["year"] >= 2024]

    pipe = Pipeline([
        ("prep", ColumnTransformer([
            ("num", "passthrough", NUMERIC),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ])),
        ("model", XGBRegressor(n_estimators=400, max_depth=4, learning_rate=0.05,
                               subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
                               random_state=42)),
    ])
    pipe.fit(train[FEATURES], train["log_price"])

    # smearing factor to undo the log transform without bias
    smear = float(np.mean(np.exp(train["log_price"] - pipe.predict(train[FEATURES]))))

    # test metrics (so the dashboard can show them). We report the error on the
    # real crore scale (MAE, RMSE) AND both R2 values: R2_log is moderate, but
    # R2_cr is ~0 because a handful of marquee bidding-war prices dominate the
    # squared error on the money scale - an honest, important caveat.
    pred_cr = np.exp(pipe.predict(test[FEATURES])) * smear
    metrics = {
        "test_mae_cr":  round(float(mean_absolute_error(test["price_cr"], pred_cr)), 3),
        "test_rmse_cr": round(float(np.sqrt(mean_squared_error(test["price_cr"], pred_cr))), 3),
        "test_r2_log":  round(float(r2_score(test["log_price"], pipe.predict(test[FEATURES]))), 3),
        "test_r2_cr":   round(float(r2_score(test["price_cr"], pred_cr)), 3),
        "within2cr_pct": round(float(100.0 * np.mean(np.abs(pred_cr - test["price_cr"]) <= 2)), 1),
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "total_rows": int(len(df)),
    }

    bundle = {
        "pipeline": pipe,
        "smear": smear,
        "numeric": NUMERIC,
        "categorical": CATEGORICAL,
        "features": FEATURES,
        "metrics": metrics,
    }
    joblib.dump(bundle, os.path.join(MODELS, "model_bundle.joblib"))

    # also save a tiny json the API/frontend can read for metrics
    with open(os.path.join(MODELS, "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    print("Saved model_bundle.joblib + metrics.json")
    print("metrics:", metrics)
    print("smear:", round(smear, 4))


if __name__ == "__main__":
    main()
