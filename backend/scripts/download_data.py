"""Download and clean the Bike Sharing hourly dataset (UCI / Kaggle Bike Sharing Demand family)."""

from __future__ import annotations

import sys
import zipfile
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
RAW_NAME = "hour.csv"
KAGGLE_NAME = "train.csv"
PROCESSED_NAME = "bike_cleaned.csv"

HOUR_URLS = [
    "https://raw.githubusercontent.com/muditp19/UCI_Bike-sharing-dataset/master/hour.csv",
    "https://raw.githubusercontent.com/udacity/deep-learning/master/first-neural-network/Bike-Sharing-Dataset/hour.csv",
]
ZIP_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/00275/Bike-Sharing-Dataset.zip"

SEASON_MAP = {1: "Winter", 2: "Spring", 3: "Summer", 4: "Fall"}
WEATHER_MAP = {
    1: "Clear",
    2: "Mist",
    3: "Light rain/snow",
    4: "Heavy rain/snow",
}
WEEKDAY_MAP = {
    0: "Sunday",
    1: "Monday",
    2: "Tuesday",
    3: "Wednesday",
    4: "Thursday",
    5: "Friday",
    6: "Saturday",
}


def download_raw(dest: Path) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for url in HOUR_URLS:
        try:
            print(f"Trying {url}")
            with urlopen(url, timeout=60) as resp:
                dest.write_bytes(resp.read())
            pd.read_csv(dest, nrows=3)
            print("Downloaded hour.csv")
            return
        except Exception as exc:  # noqa: BLE001
            print(f"  failed: {exc}")
            if dest.exists():
                dest.unlink()
    print(f"Trying {ZIP_URL}")
    with urlopen(ZIP_URL, timeout=90) as resp:
        zf = zipfile.ZipFile(BytesIO(resp.read()))
        dest.write_bytes(zf.read("hour.csv"))
    print("Extracted hour.csv from UCI zip")


def map_kaggle_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Map Kaggle Bike Sharing Demand train.csv names onto the hourly schema."""
    df = df.copy()
    rename = {
        "datetime": "datetime_raw",
        "weather": "weathersit",
        "humidity": "hum",
        "count": "cnt",
    }
    df = df.rename(columns={k: v for k, v in rename.items() if k in df.columns})
    if "datetime_raw" in df.columns:
        ts = pd.to_datetime(df["datetime_raw"], errors="coerce")
        df["dteday"] = ts.dt.date.astype(str)
        df["hr"] = ts.dt.hour
        df["mnth"] = ts.dt.month
        df["weekday"] = ts.dt.dayofweek.map(lambda d: (d + 1) % 7)  # pandas Mon=0 -> dataset Sun=0
        df["yr"] = (ts.dt.year == 2012).astype(int)
        df["year"] = ts.dt.year
    if "instant" not in df.columns:
        df["instant"] = np.arange(1, len(df) + 1)
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = map_kaggle_columns(df)
    required = [
        "instant",
        "dteday",
        "season",
        "yr",
        "mnth",
        "hr",
        "holiday",
        "weekday",
        "workingday",
        "weathersit",
        "temp",
        "atemp",
        "hum",
        "windspeed",
        "casual",
        "registered",
        "cnt",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    before = len(df)
    df = df.drop_duplicates(subset=["dteday", "hr"], keep="first")
    print(f"Removed {before - len(df)} duplicate timestamp rows")

    df["dteday"] = pd.to_datetime(df["dteday"], errors="coerce")
    df = df.dropna(subset=["dteday"])

    for col in ["season", "yr", "mnth", "hr", "holiday", "weekday", "workingday", "weathersit"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df[df["hr"].between(0, 23)]
    df = df[df["mnth"].between(1, 12)]
    df = df[df["season"].between(1, 4)]
    df = df[df["weathersit"].between(1, 4)]
    df = df[df["weekday"].between(0, 6)]

    for col in ["temp", "atemp", "hum", "windspeed", "casual", "registered", "cnt"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Impossible / invalid weather or demand
    df = df[df["hum"].between(0, 1)]
    df = df[df["temp"].between(0, 1)]
    df = df[df["windspeed"].between(0, 1)]
    df = df[df["cnt"] >= 0]
    df = df[df["casual"] >= 0]
    df = df[df["registered"] >= 0]

    # Fill remaining numeric gaps with median (documented; dataset is nearly complete)
    for col in ["temp", "atemp", "hum", "windspeed"]:
        df[col] = df[col].fillna(df[col].median())

    df["season_name"] = df["season"].map(SEASON_MAP)
    df["weather_name"] = df["weathersit"].map(WEATHER_MAP)
    df["weekday_name"] = df["weekday"].map(WEEKDAY_MAP)
    df["year"] = df["yr"].map({0: 2011, 1: 2012})
    df["temp_c"] = (df["temp"] * 41).round(2)
    df["atemp_c"] = (df["atemp"] * 50).round(2)
    df["humidity_pct"] = (df["hum"] * 100).round(1)
    df["windspeed_scaled"] = (df["windspeed"] * 67).round(2)
    df["datetime"] = df["dteday"] + pd.to_timedelta(df["hr"], unit="h")
    df["is_weekend"] = df["weekday"].isin([0, 6]).astype(int)
    df["hum_zero"] = (df["hum"] == 0).astype(int)
    df["windspeed_zero"] = (df["windspeed"] == 0).astype(int)

    df = df.sort_values(["datetime", "instant"]).reset_index(drop=True)
    return df


def main() -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    dest = RAW_DIR / RAW_NAME
    kaggle = RAW_DIR / KAGGLE_NAME
    if kaggle.exists():
        dest = kaggle
        print(f"Using Kaggle file: {kaggle}")
    elif not dest.exists():
        download_raw(dest)
    else:
        print(f"Using local file: {dest}")

    raw = pd.read_csv(dest)
    print(f"Raw shape: {raw.shape}")
    cleaned = clean(raw)
    out = PROCESSED_DIR / PROCESSED_NAME
    cleaned.to_csv(out, index=False)
    print(f"Cleaned shape: {cleaned.shape}")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
