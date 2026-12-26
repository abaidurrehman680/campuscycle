# CampusCycle Project Report

## Problem

CampusCycle studies hourly Capital Bikeshare demand so a student can explain when rentals rise or fall, estimate a historical scenario, and ask cited domain questions.

## Dataset

The app uses the UCI Bike Sharing hourly file (`hour.csv`, 17,379 rows, 2011-2012). This is the complete Capital Bikeshare source behind the Kaggle Bike Sharing Demand competition. Kaggle `train.csv` is incomplete within each month and is not required. If a local `train.csv` is added, the cleaner maps its columns.

Links:

- UCI: https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset
- Kaggle: https://www.kaggle.com/c/bike-sharing-demand

## Cleaning

The cleaner checks schema, drops duplicate timestamps, removes invalid codes, keeps `windspeed = 0` as calm, flags `hum = 0`, maps season 1 to Winter, and creates display fields plus `is_weekend`. Details: `docs/cleaning_decisions.md`.

## EDA

Fifteen Matplotlib/Seaborn charts are saved in `docs/figures/`. Main findings: right-skewed counts, 08:00 and 17:00 peaks, flatter weekend profiles, lower demand in rain and winter, positive temperature association, and registered riders dominating commute peaks.

## Machine learning

The required model is Linear Regression with one-hot encoding. The baseline is the training-set mean by hour and working day. Random Forest and a log1p Linear Regression variant are comparison models only. The split is chronological 80/20. Casual and registered counts are never features.

Holdout metrics on the original count scale:

| Model | MAE | RMSE | R² |
|-------|-----|------|----|
| Hour + working-day baseline | 101.55 | 144.92 | 0.568 |
| Linear Regression (served) | 98.69 | 133.82 | 0.632 |
| Log1p Linear Regression | 80.38 | 117.38 | 0.717 |
| Random Forest (comparison) | 66.48 | 97.08 | 0.806 |

Linear Regression still beats the required baseline, but it underfits sharp commute peaks. Diagnostic plots: `docs/figures/ml_*.png`.

## Application

FastAPI serves filtered KPIs, charts, searchable records, CSV export, prediction, scenario comparison, and RAG. The React dashboard uses only live API values. The assistant routes numeric dataset questions to analytics functions and cites public sources for knowledge questions.

## Limitations

- Historical 2011-2012 citywide counts, not live station inventory.
- Linear Regression cannot follow every nonlinear commute spike.
- Scenario outputs are model estimates, not an operations forecast.
- GitHub is public at https://github.com/abaidurrehman680/campuscycle. The live dashboard is https://campuscycle-ui.vercel.app and the live API is https://campuscycle-api.vercel.app. Render required a payment method, so Vercel was used instead. No payment card was added.
