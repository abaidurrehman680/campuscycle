from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "demand_lr.joblib"
META_PATH = ROOT / "models" / "model_meta.json"
SAMPLE_PATH = ROOT / "models" / "holdout_sample.csv"


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model missing at {MODEL_PATH}. Run scripts/train_model.py")
    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def load_meta() -> dict[str, Any]:
    if not META_PATH.exists():
        raise FileNotFoundError(f"Model meta missing at {META_PATH}")
    with open(META_PATH, encoding="utf-8") as f:
        return json.load(f)


def _to_model_row(payload: dict[str, Any]) -> pd.DataFrame:
    year = int(payload["year"])
    yr = 0 if year == 2011 else 1
    temp_c = float(payload["temp_c"])
    atemp_c = float(payload.get("atemp_c") if payload.get("atemp_c") is not None else temp_c)
    humidity_pct = float(payload["humidity_pct"])
    windspeed = float(payload["windspeed"])
    return pd.DataFrame(
        [
            {
                "season": int(payload["season"]),
                "mnth": int(payload["mnth"]),
                "hr": int(payload["hr"]),
                "weekday": int(payload["weekday"]),
                "weathersit": int(payload["weathersit"]),
                "yr": yr,
                "holiday": int(payload["holiday"]),
                "workingday": int(payload["workingday"]),
                "temp": max(0.0, min(1.0, temp_c / 41.0)),
                "atemp": max(0.0, min(1.0, atemp_c / 50.0)),
                "hum": max(0.0, min(1.0, humidity_pct / 100.0)),
                "windspeed": max(0.0, min(1.0, windspeed / 67.0)),
            }
        ]
    )


def predict_demand(payload: dict[str, Any]) -> dict[str, Any]:
    model = load_model()
    meta = load_meta()
    row = _to_model_row(payload)
    pred = float(model.predict(row)[0])
    pred = max(0.0, round(pred, 1))
    metrics = meta.get("metrics", {})
    return {
        "predicted_rentals": pred,
        "unit": "bikes per hour",
        "model_metrics": {
            "mae": metrics.get("mae"),
            "rmse": metrics.get("rmse"),
            "r2": metrics.get("r2"),
            "baseline": metrics.get("baseline"),
            "random_forest": metrics.get("random_forest"),
            "linear_log1p": metrics.get("linear_log1p"),
            "split": metrics.get("split"),
            "underfit_note": metrics.get("underfit_note"),
        },
        "limitation": metrics.get("notes"),
    }


def holdout_sample() -> list[dict[str, Any]]:
    if not SAMPLE_PATH.exists():
        return []
    df = pd.read_csv(SAMPLE_PATH)
    df["predicted"] = df["predicted"].round(1)
    return df.to_dict(orient="records")
