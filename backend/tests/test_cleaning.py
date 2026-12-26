from __future__ import annotations

import pandas as pd

from download_data import clean


def _row(**overrides):
    base = {
        "instant": 1,
        "dteday": "2011-01-01",
        "season": 1,
        "yr": 0,
        "mnth": 1,
        "hr": 8,
        "holiday": 0,
        "weekday": 6,
        "workingday": 0,
        "weathersit": 1,
        "temp": 0.24,
        "atemp": 0.28,
        "hum": 0.8,
        "windspeed": 0.0,
        "casual": 3,
        "registered": 13,
        "cnt": 16,
    }
    base.update(overrides)
    return base


def test_clean_keeps_calm_wind_and_flags_zero_humidity():
    df = pd.DataFrame(
        [
            _row(),
            _row(instant=2, hr=9, hum=0.0, windspeed=0.2, casual=5, registered=10, cnt=15),
        ]
    )
    out = clean(df)
    assert len(out) == 2
    assert int(out.loc[out["hr"] == 8, "windspeed_zero"].iloc[0]) == 1
    assert int(out.loc[out["hr"] == 9, "hum_zero"].iloc[0]) == 1
    assert out.loc[out["hr"] == 8, "season_name"].iloc[0] == "Winter"
    assert "is_weekend" in out.columns


def test_clean_drops_duplicate_timestamps_and_invalid_hours():
    df = pd.DataFrame(
        [
            _row(),
            _row(instant=2),
            _row(instant=3, hr=30),
        ]
    )
    out = clean(df)
    assert len(out) == 1
    assert int(out.iloc[0]["hr"]) == 8
