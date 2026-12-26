"""Train demand models with a chronological split and save diagnostics."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed" / "bike_cleaned.csv"
MODEL_DIR = ROOT / "models"
FIG_DIR = ROOT.parent / "docs" / "figures"

CATEGORICAL = ["season", "mnth", "hr", "weekday", "weathersit"]
NUMERIC = ["yr", "holiday", "workingday", "temp", "atemp", "hum", "windspeed"]
TARGET = "cnt"
FEATURES = CATEGORICAL + NUMERIC


def build_preprocess() -> ColumnTransformer:
    cat = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    num = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    return ColumnTransformer(transformers=[("cat", cat, CATEGORICAL), ("num", num, NUMERIC)])


def build_lr() -> Pipeline:
    return Pipeline(steps=[("preprocess", build_preprocess()), ("model", LinearRegression())])


def build_rf() -> Pipeline:
    return Pipeline(
        steps=[
            ("preprocess", build_preprocess()),
            (
                "model",
                RandomForestRegressor(
                    n_estimators=120,
                    max_depth=16,
                    min_samples_leaf=2,
                    random_state=42,
                    n_jobs=-1,
                ),
            ),
        ]
    )


def metric_block(y_true, y_pred) -> dict:
    y_pred = np.clip(y_pred, 0, None)
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "r2": float(r2_score(y_true, y_pred)),
    }


def hour_work_baseline(train: pd.DataFrame, test: pd.DataFrame) -> np.ndarray:
    table = train.groupby(["hr", "workingday"])[TARGET].mean()
    fallback = float(train[TARGET].mean())
    preds = []
    for row in test.itertuples(index=False):
        preds.append(float(table.get((row.hr, row.workingday), fallback)))
    return np.array(preds, dtype=float)


def save_diagnostics(test: pd.DataFrame, pred: np.ndarray) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    actual = test[TARGET].to_numpy()
    resid = actual - pred

    plt.figure(figsize=(6, 6))
    plt.scatter(actual, pred, alpha=0.25, color="#1D4ED8")
    lim = max(actual.max(), pred.max())
    plt.plot([0, lim], [0, lim], color="#CA8A04")
    plt.xlabel("Actual cnt")
    plt.ylabel("Predicted cnt")
    plt.title("Linear Regression: actual vs predicted")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "ml_actual_vs_pred.png", dpi=140)
    plt.close()

    plt.figure(figsize=(7, 4))
    plt.scatter(pred, resid, alpha=0.25, color="#0F766E")
    plt.axhline(0, color="#CA8A04")
    plt.xlabel("Predicted cnt")
    plt.ylabel("Residual (actual - predicted)")
    plt.title("Linear Regression residuals")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "ml_residuals.png", dpi=140)
    plt.close()

    err = (
        pd.DataFrame({"hr": test["hr"].to_numpy(), "abs_err": np.abs(resid)})
        .groupby("hr")["abs_err"]
        .mean()
    )
    plt.figure(figsize=(9, 4))
    plt.bar(err.index, err.values, color="#1D4ED8")
    plt.xlabel("Hour")
    plt.ylabel("MAE")
    plt.title("Linear Regression error by hour")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "ml_error_by_hour.png", dpi=140)
    plt.close()


def main() -> int:
    if not PROCESSED.exists():
        print(f"Missing {PROCESSED}. Run download_data.py first.")
        return 1

    df = pd.read_csv(PROCESSED, parse_dates=["datetime"])
    df = df.sort_values("datetime").reset_index(drop=True)

    split_idx = int(len(df) * 0.8)
    train = df.iloc[:split_idx]
    test = df.iloc[split_idx:]

    X_train, y_train = train[FEATURES], train[TARGET]
    X_test, y_test = test[FEATURES], test[TARGET]

    baseline_pred = hour_work_baseline(train, test)
    baseline = metric_block(y_test, baseline_pred)
    baseline["method"] = "train_mean_by_hour_and_workingday"

    lr = build_lr()
    lr.fit(X_train, y_train)
    lr_pred = np.clip(lr.predict(X_test), 0, None)
    lr_metrics = metric_block(y_test, lr_pred)

    rf = build_rf()
    rf.fit(X_train, y_train)
    rf_pred = np.clip(rf.predict(X_test), 0, None)
    rf_metrics = metric_block(y_test, rf_pred)

    lr_log = TransformedTargetRegressor(regressor=build_lr(), func=np.log1p, inverse_func=np.expm1)
    lr_log.fit(X_train, y_train)
    log_pred = np.clip(lr_log.predict(X_test), 0, None)
    log_metrics = metric_block(y_test, log_pred)

    # Official served model remains Linear Regression (interpretable required model).
    metrics = {
        **lr_metrics,
        "n_train": int(len(train)),
        "n_test": int(len(test)),
        "train_end": str(train["datetime"].max()),
        "test_start": str(test["datetime"].min()),
        "split": "chronological_80_20",
        "features": FEATURES,
        "target": TARGET,
        "baseline": baseline,
        "random_forest": rf_metrics,
        "linear_log1p": log_metrics,
        "notes": (
            "casual and registered were excluded because they sum to cnt (target leakage). "
            "A chronological split was used so future hours are not used to train on the past. "
            "Linear Regression is the required interpretable model. It underfits sharp commute peaks "
            "(see docs/figures/ml_error_by_hour.png) because demand is not perfectly linear. "
            "Random Forest is reported as a comparison model only. "
            "This is a historical estimate, not a live operations forecast."
        ),
        "underfit_note": (
            "Largest Linear Regression errors concentrate in morning and evening commute hours, "
            "where demand jumps faster than a straight-line model can follow."
        ),
    }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(lr, MODEL_DIR / "demand_lr.joblib")
    joblib.dump(rf, MODEL_DIR / "demand_rf.joblib")
    save_diagnostics(test, lr_pred)

    meta = {
        "metrics": metrics,
        "options": {
            "seasons": [
                {"value": 1, "label": "Winter"},
                {"value": 2, "label": "Spring"},
                {"value": 3, "label": "Summer"},
                {"value": 4, "label": "Fall"},
            ],
            "weathers": [
                {"value": 1, "label": "Clear"},
                {"value": 2, "label": "Mist"},
                {"value": 3, "label": "Light rain/snow"},
                {"value": 4, "label": "Heavy rain/snow"},
            ],
            "weekdays": [
                {"value": 0, "label": "Sunday"},
                {"value": 1, "label": "Monday"},
                {"value": 2, "label": "Tuesday"},
                {"value": 3, "label": "Wednesday"},
                {"value": 4, "label": "Thursday"},
                {"value": 5, "label": "Friday"},
                {"value": 6, "label": "Saturday"},
            ],
            "hours": list(range(24)),
            "months": list(range(1, 13)),
            "years": [2011, 2012],
        },
    }
    with open(MODEL_DIR / "model_meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    sample = test[["datetime", "cnt"]].copy()
    sample["predicted"] = lr_pred
    sample.tail(168).to_csv(MODEL_DIR / "holdout_sample.csv", index=False)

    print(json.dumps(metrics, indent=2))
    print(f"Saved model -> {MODEL_DIR / 'demand_lr.joblib'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
