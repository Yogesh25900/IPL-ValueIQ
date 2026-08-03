"""
Flask API for the IPL player-value dashboard.

It loads the trained model bundle and serves JSON to the React frontend:
  GET  /api/overview            - headline metrics + project summary
  GET  /api/feature-meta        - how to build the prediction form (ranges/options)
  GET  /api/players             - players to autofill the form (with actual price)
  POST /api/predict             - feature dict in -> predicted price out
  GET  /api/feature-importance  - SHAP ranking (RQ1)
  GET  /api/fairness            - group bias tables (RQ2)
  GET  /api/charts/<folder>/<file> - serve a generated PNG chart
"""

import os
import numpy as np
import pandas as pd
import joblib
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

ROOT   = r"D:\ipl predict thesis"
BUNDLE = os.path.join(ROOT, "models", "model_bundle.joblib")
DATA   = os.path.join(ROOT, "data", "processed", "model_data.csv")
IMPORTANCE = os.path.join(ROOT, "eval", "feature_importance.csv")
PREDS      = os.path.join(ROOT, "data", "processed", "test_predictions.csv")
COMPARISON = os.path.join(ROOT, "eval", "model_comparison.csv")
CHART_DIRS = {"eda": os.path.join(ROOT, "eda"),
              "eval": os.path.join(ROOT, "eval"),
              "fairness": os.path.join(ROOT, "fairness")}

# nice human labels for the form
LABELS = {
    "recent_matches": "Matches last season", "recent_runs": "Runs last season",
    "recent_wickets": "Wickets last season", "recent_bat_sr": "Strike rate last season",
    "recent_econ": "Economy last season", "career_matches": "Career matches",
    "career_runs": "Career runs", "career_wickets": "Career wickets",
    "career_bat_avg": "Career batting average", "career_bat_sr": "Career strike rate",
    "career_boundary_pct": "Career boundary %", "career_bowl_econ": "Career economy",
    "career_bowl_avg": "Career bowling average", "career_dot_pct": "Career dot-ball %",
    "career_catches": "Career catches", "career_field_dismissals": "Career fielding dismissals",
    "career_seasons": "Seasons played", "seasons_since_last": "Seasons since last played",
}

app = Flask(__name__)
CORS(app)

bundle = joblib.load(BUNDLE)
PIPE, SMEAR = bundle["pipeline"], bundle["smear"]
NUMERIC, CATEGORICAL, FEATURES = bundle["numeric"], bundle["categorical"], bundle["features"]
df = pd.read_csv(DATA)


def predict_price(feat: dict) -> float:
    """take a feature dict, return predicted price in crore."""
    row = {c: feat.get(c, np.nan) for c in FEATURES}
    X = pd.DataFrame([row])[FEATURES]
    for c in NUMERIC:
        X[c] = pd.to_numeric(X[c], errors="coerce")
    log_pred = PIPE.predict(X)[0]
    return float(np.exp(log_pred) * SMEAR)


@app.get("/api/overview")
def overview():
    top = pd.read_csv(IMPORTANCE).head(6)["feature"].tolist() if os.path.exists(IMPORTANCE) else []
    return jsonify({
        "metrics": bundle["metrics"],
        "top_features": top,
        "price_summary": {
            "median_cr": round(float(df["price_cr"].median()), 2),
            "mean_cr": round(float(df["price_cr"].mean()), 2),
            "max_cr": round(float(df["price_cr"].max()), 2),
        },
    })


@app.get("/api/feature-meta")
def feature_meta():
    numeric = []
    for c in NUMERIC:
        s = pd.to_numeric(df[c], errors="coerce")
        numeric.append({
            "name": c, "label": LABELS.get(c, c),
            "min": round(float(s.min()), 1), "max": round(float(s.max()), 1),
            "median": round(float(s.median()), 1),
        })
    categorical = [{"name": c, "label": LABELS.get(c, c.title()),
                    "options": sorted(df[c].dropna().unique().tolist())} for c in CATEGORICAL]
    return jsonify({"numeric": numeric, "categorical": categorical})


@app.get("/api/players")
def players():
    out = []
    for _, r in df.sort_values(["player", "year"]).iterrows():
        feats = {c: (None if pd.isna(r[c]) else (round(float(r[c]), 2)
                 if c in NUMERIC else r[c])) for c in FEATURES}
        out.append({
            "id": f"{r['player']}__{int(r['year'])}",
            "label": f"{r['player']} ({int(r['year'])})",
            "actual_cr": round(float(r["price_cr"]), 2),
            "features": feats,
        })
    return jsonify(out)


@app.post("/api/predict")
def predict():
    feat = (request.get_json() or {}).get("features", {})
    return jsonify({"predicted_cr": round(predict_price(feat), 2)})


@app.get("/api/feature-importance")
def importance():
    if not os.path.exists(IMPORTANCE):
        return jsonify([])
    imp = pd.read_csv(IMPORTANCE).head(12)
    imp["label"] = imp["feature"].map(lambda f: LABELS.get(f, f))
    return jsonify(imp[["feature", "label", "mean_abs_shap"]].to_dict("records"))


@app.get("/api/fairness")
def fairness():
    """recompute group bias on the test set using the loaded model."""
    test = df[df["year"] >= 2024].copy()
    test["pred_cr"] = np.exp(PIPE.predict(test[FEATURES])) * SMEAR
    test["career_stage"] = pd.cut(test["career_seasons"], bins=[0, 2, 6, 100],
                                  labels=["Rookie", "Established", "Veteran"])

    def grp(col, keep=None):
        d = test if keep is None else test[test[col].isin(keep)]
        rows = []
        for g, s in d.groupby(col, observed=True):
            rows.append({
                "group": str(g), "n": int(len(s)),
                "mean_actual": round(float(s["price_cr"].mean()), 2),
                "mean_pred": round(float(s["pred_cr"].mean()), 2),
                "median_signed_error": round(float((s["pred_cr"] - s["price_cr"]).median()), 2),
            })
        return rows

    return jsonify({
        "origin": grp("origin", keep=["Indian", "Overseas"]),
        "role": grp("role"),
        "career_stage": grp("career_stage"),
    })


@app.get("/api/test-predictions")
def test_predictions():
    """actual vs predicted on the held-out 2024-25 test set (for the data table)."""
    if not os.path.exists(PREDS):
        return jsonify([])
    p = pd.read_csv(PREDS)
    p["pred_cr"] = p["pred_cr"].round(2)
    p["signed_error_cr"] = (p["pred_cr"] - p["price_cr"]).round(2)
    p["abs_error_cr"] = p["abs_error_cr"].round(2)
    return jsonify(p.to_dict("records"))


@app.get("/api/model-comparison")
def model_comparison():
    """the five-model comparison table (for the bar chart)."""
    if not os.path.exists(COMPARISON):
        return jsonify([])
    c = pd.read_csv(COMPARISON).rename(columns={"Unnamed: 0": "model"})
    return jsonify(c.to_dict("records"))


@app.get("/api/charts/<folder>/<path:fname>")
def charts(folder, fname):
    if folder not in CHART_DIRS:
        return "not found", 404
    return send_from_directory(CHART_DIRS[folder], fname)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
