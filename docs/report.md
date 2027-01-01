# CampusCycle Project Report

## Team

This is a joint semester project. Both members built CampusCycle together and share responsibility for the complete solution.

| Member | Roll number |
|--------|-------------|
| Abaid Ur Rehman | MSDSF26M011 |
| Haris Munir | MSDSF26M025 |

Abaid Ur Rehman (MSDSF26M011) and Haris Munir (MSDSF26M025) built CampusCycle together. Their shared work covers dataset cleaning, exploratory analysis, Linear Regression evaluation, FastAPI services, the React dashboard, the cited RAG assistant, documentation, and viva preparation. Each member is expected to explain the full pipeline, including leakage prevention, chronological splitting, live API wiring, and assistant citations.

GitHub history currently shows commits from Abaid Ur Rehman's account. Haris Munir's GitHub username is `MuhammadHaris2569`. A collaborator invite was sent so he can accept access and push a real commit from his own account. No commit was created in his name on this repository. His project contribution is documented here.

## Problem

CampusCycle studies hourly Capital Bikeshare demand so the team can explain when rentals rise or fall, estimate a historical scenario, and ask cited domain questions.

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

The required model is Linear Regression with one-hot encoding. The baseline is the training-set mean by hour and working day. Random Forest and a log1p Linear Regression variant are comparison models only. The split is chronological 80/20: the first 13,903 hours train the model and the last 3,476 hours test it. No random shuffle is used. Casual and registered counts are never features.

Fresh Linear Regression metrics from the latest training run:

| Split | Rows | MAE | RMSE | R² |
|-------|------|-----|------|----|
| Train | 13,903 | 63.88 | 90.43 | 0.707 |
| Test | 3,476 | 98.69 | 133.82 | 0.632 |

Holdout comparison on the original count scale:

| Model | MAE | RMSE | R² |
|-------|-----|------|----|
| Hour + working-day baseline | 101.55 | 144.92 | 0.568 |
| Linear Regression (served) | 98.69 | 133.82 | 0.632 |
| Log1p Linear Regression | 80.38 | 117.38 | 0.717 |
| Random Forest (comparison) | 66.48 | 97.08 | 0.806 |

Linear Regression still beats the required baseline on the holdout set, but it underfits sharp commute peaks. Diagnostic plots: `docs/figures/ml_*.png`.

## Application

FastAPI serves filtered KPIs, charts, searchable records, CSV export, prediction, scenario comparison, and RAG. The React dashboard uses only live API values. Overview, Explore, Insights and analytics, Predictions, Scenario compare, AI Assistant, and About are all working modules. The assistant routes numeric dataset questions to analytics functions and cites public sources for knowledge questions. The author has a personal Grok Build subscription on the $100 plan and used its API to build the CampusCycle AI assistant. The live backend reads `XAI_API_KEY` and calls the xAI Grok API with model `grok-4.7`.

The website was polished for a professional production look: consistent layout and typography, loading and empty states, and a footer on every page that reads `Created by Abidur Rahman and Haris Munir`.

Created by Abaid Ur Rehman (MSDSF26M011) and Haris Munir (MSDSF26M025).

## Deployment and sharing

Required submission links:

- GitHub repository: https://github.com/abaidurrehman680/campuscycle
- Live dashboard: https://campuscycle-ui.vercel.app
- Live API: https://campuscycle-api.vercel.app

LinkedIn post: https://www.linkedin.com/feed/update/urn:li:activity:7544784960637915136/

The live dashboard and API are hosted on Vercel. Render required a payment method, so Vercel was used instead. No payment card was added.

## Limitations

- Historical 2011-2012 citywide counts, not live station inventory.
- Linear Regression cannot follow every nonlinear commute spike.
- Scenario outputs are model estimates, not an operations forecast.
