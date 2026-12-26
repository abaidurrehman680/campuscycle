"""Create EDA notebook and save 15 Matplotlib/Seaborn figures with findings."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed" / "bike_cleaned.csv"
NB_PATH = ROOT / "notebooks" / "eda_campuscycle.ipynb"
FIG = ROOT / "notebooks" / "figures"
DOCS_FIG = ROOT.parent / "docs" / "figures"


def cell(cell_type: str, source: str):
    c = {
        "cell_type": cell_type,
        "metadata": {},
        "source": [line + "\n" for line in source.strip("\n").split("\n")],
    }
    if cell_type == "code":
        c["execution_count"] = None
        c["outputs"] = []
    return c


def save_figures(df: pd.DataFrame) -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")

    miss = df.isna().mean().sort_values(ascending=False) * 100
    plt.figure(figsize=(10, 5))
    sns.barplot(x=miss.values, y=miss.index, color="#1D4ED8")
    plt.xlabel("% missing")
    plt.title("Missing values by column")
    plt.tight_layout()
    plt.savefig(FIG / "01_missing.png", dpi=140)
    plt.close()

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    sns.histplot(df["cnt"], bins=40, ax=axes[0], color="#1D4ED8")
    axes[0].set_title("Hourly rental count")
    sns.histplot(np.log1p(df["cnt"]), bins=40, ax=axes[1], color="#F5C518")
    axes[1].set_title("log1p(cnt)")
    plt.tight_layout()
    plt.savefig(FIG / "02_cnt_distribution.png", dpi=140)
    plt.close()

    hourly = df.groupby("hr")["cnt"].mean()
    plt.figure(figsize=(10, 4))
    sns.lineplot(x=hourly.index, y=hourly.values, marker="o", color="#1D4ED8")
    plt.title("Average rentals by hour")
    plt.xlabel("Hour")
    plt.tight_layout()
    plt.savefig(FIG / "03_hourly_demand.png", dpi=140)
    plt.close()

    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    plt.figure(figsize=(10, 4))
    sns.barplot(data=df, x="weekday_name", y="cnt", order=order, color="#0F766E", errorbar=None)
    plt.title("Average rentals by weekday")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(FIG / "04_weekday.png", dpi=140)
    plt.close()

    plt.figure(figsize=(8, 4))
    sns.barplot(
        data=df,
        x="season_name",
        y="cnt",
        order=["Winter", "Spring", "Summer", "Fall"],
        color="#CA8A04",
        errorbar=None,
    )
    plt.title("Average rentals by season")
    plt.tight_layout()
    plt.savefig(FIG / "05_season.png", dpi=140)
    plt.close()

    plt.figure(figsize=(8, 4))
    sns.barplot(data=df, x="weather_name", y="cnt", color="#0369A1", errorbar=None)
    plt.title("Average rentals by weather")
    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig(FIG / "06_weather.png", dpi=140)
    plt.close()

    monthly = df.groupby("mnth")["cnt"].mean()
    plt.figure(figsize=(10, 4))
    sns.lineplot(x=monthly.index, y=monthly.values, marker="o", color="#1D4ED8")
    plt.title("Average rentals by month")
    plt.xlabel("Month")
    plt.tight_layout()
    plt.savefig(FIG / "07_monthly.png", dpi=140)
    plt.close()

    sample = df.sample(min(2500, len(df)), random_state=42)
    plt.figure(figsize=(8, 5))
    sns.scatterplot(data=sample, x="temp_c", y="cnt", alpha=0.35, color="#1D4ED8")
    plt.title("Temperature vs hourly rentals")
    plt.tight_layout()
    plt.savefig(FIG / "08_temp_vs_cnt.png", dpi=140)
    plt.close()

    heat = df.pivot_table(index="weekday", columns="hr", values="cnt", aggfunc="mean")
    plt.figure(figsize=(12, 4.5))
    sns.heatmap(heat, cmap="YlOrBr")
    plt.title("Demand heatmap: weekday x hour")
    plt.tight_layout()
    plt.savefig(FIG / "09_heatmap.png", dpi=140)
    plt.close()

    cols = ["temp_c", "humidity_pct", "windspeed_scaled", "casual", "registered", "cnt", "hr"]
    plt.figure(figsize=(8, 6))
    sns.heatmap(df[cols].corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0)
    plt.title("Correlation heatmap")
    plt.tight_layout()
    plt.savefig(FIG / "10_correlation.png", dpi=140)
    plt.close()

    # 11 working day vs weekend by hour
    hourly_type = (
        df.assign(day_type=np.where(df["workingday"] == 1, "Working day", "Weekend/Holiday"))
        .groupby(["hr", "day_type"])["cnt"]
        .mean()
        .reset_index()
    )
    plt.figure(figsize=(10, 4))
    sns.lineplot(data=hourly_type, x="hr", y="cnt", hue="day_type", marker="o")
    plt.title("Working day vs weekend/holiday by hour")
    plt.tight_layout()
    plt.savefig(FIG / "11_work_vs_weekend_hour.png", dpi=140)
    plt.close()

    # 12 humidity
    sample = df.sample(min(2500, len(df)), random_state=42)
    plt.figure(figsize=(8, 5))
    sns.scatterplot(data=sample, x="humidity_pct", y="cnt", alpha=0.35, color="#0369A1")
    plt.title("Humidity vs hourly rentals")
    plt.tight_layout()
    plt.savefig(FIG / "12_humidity_vs_cnt.png", dpi=140)
    plt.close()

    # 13 windspeed
    plt.figure(figsize=(8, 5))
    sns.scatterplot(data=sample, x="windspeed_scaled", y="cnt", alpha=0.35, color="#0F766E")
    plt.title("Wind speed vs hourly rentals")
    plt.tight_layout()
    plt.savefig(FIG / "13_wind_vs_cnt.png", dpi=140)
    plt.close()

    # 14 holiday vs working day
    hol = df.assign(
        label=np.where(df["holiday"] == 1, "Holiday", np.where(df["workingday"] == 1, "Working day", "Weekend"))
    )
    plt.figure(figsize=(8, 4))
    sns.barplot(data=hol, x="label", y="cnt", errorbar=None, color="#CA8A04")
    plt.title("Holiday vs working day vs weekend")
    plt.tight_layout()
    plt.savefig(FIG / "14_holiday.png", dpi=140)
    plt.close()

    # 15 casual vs registered by hour
    mix = df.groupby("hr")[["casual", "registered"]].mean()
    plt.figure(figsize=(10, 4))
    plt.plot(mix.index, mix["registered"], label="Registered", color="#1D4ED8")
    plt.plot(mix.index, mix["casual"], label="Casual", color="#F5C518")
    plt.legend()
    plt.title("Casual vs registered riders by hour")
    plt.tight_layout()
    plt.savefig(FIG / "15_casual_registered.png", dpi=140)
    plt.close()


def write_notebook() -> None:
    cells = [
        cell(
            "markdown",
            """# CampusCycle — Exploratory Data Analysis

**Dataset:** UCI / Kaggle Bike Sharing hourly records (Capital Bikeshare, 2011–2012)

## Cleaning decisions
1. Drop duplicate date+hour timestamps.
2. Parse dates and keep valid hours 0–23, months 1–12, seasons 1–4.
3. Keep weather/humidity/wind in valid normalized ranges.
4. Drop negative rental counts.
5. Map season 1 to Winter because January belongs to season 1.
6. Convert normalized weather fields to Celsius, humidity %, and wind speed for interpretation.
7. Never use `casual` or `registered` as model inputs because they sum to `cnt`.""",
        ),
        cell(
            "code",
            """from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
df = pd.read_csv(Path("..") / "data" / "processed" / "bike_cleaned.csv", parse_dates=["datetime"])
print(df.shape)
df.head()""",
        ),
        cell("markdown", "## Figures\nSaved charts live in `notebooks/figures/` and `docs/figures/`."),
        cell(
            "code",
            """from IPython.display import Image, display
from pathlib import Path
fig_dir = Path("figures")
findings = [
    ("01_missing.png", "Missing values: the cleaned extract has no remaining missing fields."),
    ("02_cnt_distribution.png", "Count distribution: hourly demand is right-skewed, with a long commute-hour tail."),
    ("03_hourly_demand.png", "Hour: weekday-style demand usually peaks around 08:00 and 17:00."),
    ("04_weekday.png", "Weekday: average demand is similar across days, but the hourly shape still differs."),
    ("05_season.png", "Season: Summer and Fall averages beat Winter."),
    ("06_weather.png", "Weather: Clear hours outsell rain or snow hours."),
    ("07_monthly.png", "Month: warmer months lift average hourly demand."),
    ("08_temp_vs_cnt.png", "Temperature: warmer temperatures associate with more rentals."),
    ("09_heatmap.png", "Heatmap: weekday x hour is the most useful rebalancing view."),
    ("10_correlation.png", "Correlation: temp is positively related to cnt; humidity is negative."),
    ("11_work_vs_weekend_hour.png", "Working day vs weekend: commute peaks flatten on weekends."),
    ("12_humidity_vs_cnt.png", "Humidity: higher humidity associates with fewer rentals."),
    ("13_wind_vs_cnt.png", "Wind: stronger wind is mildly associated with lower demand."),
    ("14_holiday.png", "Holiday: holiday averages sit closer to leisure patterns than commute days."),
    ("15_casual_registered.png", "Casual vs registered: registered riders dominate commute peaks."),
]
for name, finding in findings:
    print(finding)
    display(Image(filename=str(fig_dir / name)))""",
        ),
        cell(
            "markdown",
            """## Key findings
1. **Count distribution:** hourly demand is right-skewed, with a long tail of busy commute hours.
2. **Hour:** two peaks appear on typical days, strongest around 08:00 and 17:00.
3. **Working day vs weekend:** commute peaks flatten on weekends; leisure demand rises later in the day.
4. **Month / season:** warmer months and Summer/Fall averages beat Winter.
5. **Weather:** Clear hours outsell rain/snow hours.
6. **Temperature:** warmer temperatures associate with more rentals.
7. **Humidity:** higher humidity associates with fewer rentals.
8. **Wind:** stronger wind is mildly associated with lower demand.
9. **Holiday:** holiday averages sit closer to weekend leisure patterns than to commute days.
10. **Heatmap:** weekday x hour view is the most useful rebalancing chart.
11. **Casual vs registered:** registered riders dominate commute peaks; casual riders matter more on weekends.
12. **Correlation:** temp is positively correlated with cnt; humidity is negatively correlated.
13. **Year:** 2012 average demand is higher than 2011, consistent with system growth.

These findings feed the React dashboard, Linear Regression model, and RAG assistant.""",
        ),
    ]
    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "cells": cells,
    }
    NB_PATH.parent.mkdir(parents=True, exist_ok=True)
    NB_PATH.write_text(json.dumps(nb, indent=2), encoding="utf-8")
    print(f"Wrote {NB_PATH}")


def main() -> None:
    df = pd.read_csv(PROCESSED, parse_dates=["datetime"])
    save_figures(df)
    write_notebook()
    DOCS_FIG.mkdir(parents=True, exist_ok=True)
    for path in FIG.glob("*.png"):
        (DOCS_FIG / path.name).write_bytes(path.read_bytes())
    print(f"Saved figures to {FIG} and {DOCS_FIG}")


if __name__ == "__main__":
    main()
