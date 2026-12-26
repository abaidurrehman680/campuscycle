from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Optional

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed" / "bike_cleaned.csv"


@lru_cache(maxsize=1)
def load_rides() -> pd.DataFrame:
    if not PROCESSED.exists():
        raise FileNotFoundError(
            f"Processed dataset missing at {PROCESSED}. Run scripts/download_data.py"
        )
    df = pd.read_csv(PROCESSED, parse_dates=["dteday", "datetime"])
    return df


def apply_filters(
    df: pd.DataFrame,
    *,
    season: Optional[str] = None,
    weather: Optional[str] = None,
    workingday: Optional[str] = None,
    year: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    hour: Optional[int] = None,
    holiday: Optional[str] = None,
    q: Optional[str] = None,
) -> pd.DataFrame:
    out = df
    if season and season.lower() != "all":
        if season.isdigit():
            out = out[out["season"] == int(season)]
        else:
            out = out[out["season_name"] == season]
    if weather and weather.lower() != "all":
        if weather.isdigit():
            out = out[out["weathersit"] == int(weather)]
        else:
            out = out[out["weather_name"] == weather]
    if workingday and workingday.lower() != "all":
        out = out[out["workingday"] == int(workingday)]
    if year is not None:
        out = out[out["year"] == year]
    if date_from:
        out = out[out["dteday"] >= pd.to_datetime(date_from)]
    if date_to:
        out = out[out["dteday"] <= pd.to_datetime(date_to)]
    if hour is not None:
        out = out[out["hr"] == hour]
    if holiday and str(holiday).lower() != "all":
        out = out[out["holiday"] == int(holiday)]
    if q:
        ql = str(q).lower().strip()
        mask = (
            out["season_name"].astype(str).str.lower().str.contains(ql, na=False)
            | out["weather_name"].astype(str).str.lower().str.contains(ql, na=False)
            | out["weekday_name"].astype(str).str.lower().str.contains(ql, na=False)
            | out["datetime"].astype(str).str.lower().str.contains(ql, na=False)
        )
        out = out[mask]
    return out


def get_filter_options(df: pd.DataFrame) -> dict:
    return {
        "seasons": ["Winter", "Spring", "Summer", "Fall"],
        "weathers": ["Clear", "Mist", "Light rain/snow", "Heavy rain/snow"],
        "years": sorted(df["year"].dropna().unique().tolist()),
        "hours": list(range(24)),
        "date_min": str(df["dteday"].min().date()),
        "date_max": str(df["dteday"].max().date()),
    }


def compute_kpis(df: pd.DataFrame) -> dict:
    if df.empty:
        return {
            "total_rentals": 0,
            "avg_hourly": 0.0,
            "avg_daily": 0.0,
            "peak_hour": None,
            "peak_hour_avg": 0.0,
            "date_from": None,
            "date_to": None,
            "records": 0,
        }
    hourly = df.groupby("hr")["cnt"].mean()
    peak_hour = int(hourly.idxmax())
    daily = df.groupby("dteday")["cnt"].sum()
    return {
        "total_rentals": int(df["cnt"].sum()),
        "avg_hourly": round(float(df["cnt"].mean()), 2),
        "avg_daily": round(float(daily.mean()), 2),
        "peak_hour": peak_hour,
        "peak_hour_avg": round(float(hourly.max()), 2),
        "date_from": str(df["dteday"].min().date()),
        "date_to": str(df["dteday"].max().date()),
        "records": int(len(df)),
        "casual_share": round(float(df["casual"].sum() / max(df["cnt"].sum(), 1) * 100), 1),
    }
