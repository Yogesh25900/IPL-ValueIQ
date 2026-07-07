"""
Phase 6: Train baselines + models and compare them (carefully).

Plan (locked in Phase 0):
  * TEMPORAL split - train on auctions up to 2023, test on 2024 & 2025.
    (predict the future from the past; a random split would leak.)
  * Baselines first  : mean, previous-price, linear regression.
  * Then             : Random Forest, XGBoost.
  * Preprocessing is inside sklearn Pipelines, so it is fit on TRAIN ONLY
    (no leakage through imputation / scaling).
  * Train on log(price); convert predictions back to crore (with a smearing
    correction so the back-transform is not biased); report MAE/RMSE/R2 in crore.

Outputs:
  models/best_model.joblib      - the winning fitted pipeline
  data/processed/test_predictions.csv - actual vs predicted on the test years
"""

import os
import numpy as np
import pandas as pd
import joblib

from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor

DATA   = r"D:\ipl predict thesis\data\processed\model_data.csv"
MODELS = r"D:\ipl predict thesis\models"
PREDS  = r"D:\ipl predict thesis\data\processed\test_predictions.csv"

CATEGORICAL = ["role", "origin"]
NUMERIC = ["seasons_since_last", "career_seasons", "career_matches", "career_runs",
           "career_bat_avg", "career_bat_sr", "career_boundary_pct", "career_wickets",
           "career_bowl_econ", "career_bowl_avg", "career_dot_pct", "career_catches",
           "career_field_dismissals", "recent_matches", "recent_runs", "recent_bat_sr",
           "recent_wickets", "recent_econ"]
FEATURES = NUMERIC + CATEGORICAL


def metrics_cr(y_true_cr, y_pred_cr, y_true_log, y_pred_log):
    """return the numbers we care about, on the real crore scale + log R2."""
    y_true_cr = np.asarray(y_true_cr); y_pred_cr = np.asarray(y_pred_cr)
    return {
        "MAE_cr":     mean_absolute_error(y_true_cr, y_pred_cr),
        "RMSE_cr":    np.sqrt(mean_squared_error(y_true_cr, y_pred_cr)),
        "R2_cr":      r2_score(y_true_cr, y_pred_cr),
        "R2_log":     r2_score(y_true_log, y_pred_log),
        "within2cr_pct": 100.0 * np.mean(np.abs(y_pred_cr - y_true_cr) <= 2),
    }


def make_preprocessor(scale, native_nan):
    """build the column preprocessor.
    scale=True for linear models; native_nan=True for XGBoost (keep NaN, no impute)."""
    if native_nan:
        num_steps = "passthrough"                      # XGBoost handles NaN itself
    else:
        steps = [("impute", SimpleImputer(strategy="median"))]
        if scale:
            steps.append(("scale", StandardScaler()))
        num_steps = Pipeline(steps)
    return ColumnTransformer([
        ("num", num_steps, NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])


def fit_predict(model, prep, X_tr, y_tr_log, X_te):
    """fit on log target, predict, undo the log with a smearing correction."""
    pipe = Pipeline([("prep", prep), ("model", model)])
    pipe.fit(X_tr, y_tr_log)
    # smearing factor = average of exp(training residuals) -> unbiased back-transform
    resid = y_tr_log - pipe.predict(X_tr)
    smear = np.mean(np.exp(resid))
    pred_te_log = pipe.predict(X_te)
    pred_te_cr = np.exp(pred_te_log) * smear
    return pipe, pred_te_log, pred_te_cr


def main():
    os.makedirs(MODELS, exist_ok=True)
    df = pd.read_csv(DATA)

    # ---- temporal split ----
    train = df[df["year"] <= 2023].copy()
    test  = df[df["year"] >= 2024].copy()
    print(f"train rows (<=2023): {len(train)}   test rows (2024-25): {len(test)}")

    X_tr, X_te = train[FEATURES], test[FEATURES]
    y_tr_log, y_te_log = train["log_price"], test["log_price"]
    y_tr_cr,  y_te_cr  = train["price_cr"], test["price_cr"]

    results = {}
    preds = {}

    # ===== Baseline 1: predict the mean (log) =====
    mean_log = y_tr_log.mean()
    smear = np.mean(np.exp(y_tr_log - mean_log))
    p_cr = np.full(len(test), np.exp(mean_log) * smear)
    p_log = np.full(len(test), mean_log)
    results["Baseline: mean"] = metrics_cr(y_te_cr, p_cr, y_te_log, p_log)

    # ===== Baseline 2: predict the player's previous auction price =====
    prev = []
    for _, r in test.iterrows():
        past = df[(df["player"] == r["player"]) & (df["year"] < r["year"])]
        prev.append(past.sort_values("year")["price_cr"].iloc[-1] if len(past)
                    else np.exp(mean_log) * smear)       # fallback: train mean
    prev = np.array(prev)
    results["Baseline: previous price"] = metrics_cr(y_te_cr, prev, y_te_log, np.log(prev))

    # ===== Baseline 3 + models =====
    model_specs = [
        ("Linear (Ridge)", Ridge(alpha=1.0), True,  False),
        ("Random Forest",  RandomForestRegressor(n_estimators=400, min_samples_leaf=2,
                                                 random_state=42, n_jobs=-1), False, False),
        ("XGBoost",        XGBRegressor(n_estimators=400, max_depth=4, learning_rate=0.05,
                                        subsample=0.8, colsample_bytree=0.8,
                                        reg_lambda=1.0, random_state=42), False, True),
    ]
    fitted = {}
    for name, model, scale, native in model_specs:
        prep = make_preprocessor(scale=scale, native_nan=native)
        pipe, p_log, p_cr = fit_predict(model, prep, X_tr, y_tr_log, X_te)
        results[name] = metrics_cr(y_te_cr, p_cr, y_te_log, p_log)
        preds[name] = p_cr
        fitted[name] = pipe

    # ---- comparison table (saved for the thesis, incl. RMSE + within-2cr) ----
    cols = ["MAE_cr", "RMSE_cr", "R2_cr", "R2_log", "within2cr_pct"]
    table = pd.DataFrame(results).T[cols].round(3)
    print("\n================ MODEL COMPARISON (test = 2024 & 2025) ================")
    print(table.to_string())
    table.to_csv(os.path.join(MODELS, "..", "eval", "model_comparison.csv"))

    # ---- model choice -------------------------------------------------------
    # Ridge often posts the lowest MAE, but as a linear model it EXTRAPOLATES to
    # absurd values for high-volume veterans (e.g. it can "predict" 20-26 cr for a
    # player who sold for 2 cr), which is neither robust nor safe to deploy.
    # We therefore adopt XGBoost as the single PRIMARY model for the whole project:
    #   * its predictions are bounded and stable (no wild extrapolation),
    #   * it gives exact SHAP values for the interpretability chapter (Phase 7),
    #   * it is the model served by the dashboard (Phase 9).
    # Every downstream artefact (predictions file, SHAP, fairness audit, API) uses
    # this same model, so the whole project is internally consistent.
    PRIMARY = "XGBoost"
    ml_only = {k: v for k, v in results.items() if k in fitted}
    lowest_mae = min(ml_only, key=lambda k: ml_only[k]["MAE_cr"])
    print(f"\nLowest-MAE model: {lowest_mae} ({results[lowest_mae]['MAE_cr']:.2f} cr)")
    print(f"PRIMARY model (deployed + interpreted): {PRIMARY} "
          f"(MAE {results[PRIMARY]['MAE_cr']:.2f} cr, RMSE {results[PRIMARY]['RMSE_cr']:.2f} cr, "
          f"R2_log {results[PRIMARY]['R2_log']:.3f}, R2_cr {results[PRIMARY]['R2_cr']:.3f})")

    # ---- how much better than each baseline? (state both, clearly) ----
    for b in ["Baseline: mean", "Baseline: previous price"]:
        bm = results[b]["MAE_cr"]; pm = results[PRIMARY]["MAE_cr"]
        print(f"  {PRIMARY} vs '{b}': {bm:.2f} -> {pm:.2f} cr ({100*(bm-pm)/bm:.0f}% better)")

    # ---- per-year test breakdown for the primary model (shows 2025 caveat) ----
    test = test.copy()
    test["pred_cr"] = preds[PRIMARY]
    print(f"\n{PRIMARY}, error by test year (MAE in crore):")
    for yr, g in test.groupby("year"):
        print(f"  {yr}:  MAE = {mean_absolute_error(g['price_cr'], g['pred_cr']):.2f} cr  (n={len(g)})")

    # ---- save PRIMARY model + its predictions (used by Phases 7, 8) ----
    joblib.dump(fitted[PRIMARY], os.path.join(MODELS, "best_model.joblib"))
    out = test[["player", "year", "role", "origin", "price_cr", "pred_cr"]].copy()
    out["abs_error_cr"] = (out["price_cr"] - out["pred_cr"]).abs()
    out.to_csv(PREDS, index=False)

    print("\n--- biggest misses (model - actual), for sanity ---")
    out["signed_err"] = out["pred_cr"] - out["price_cr"]
    print(out.reindex(out["abs_error_cr"].sort_values(ascending=False).index)
          .head(6)[["player", "year", "price_cr", "pred_cr"]].round(2).to_string(index=False))

    print("\nSaved best model ->", os.path.join(MODELS, "best_model.joblib"))
    print("Saved predictions ->", PREDS)


if __name__ == "__main__":
    main()
