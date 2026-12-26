# CampusCycle — Smart Bicycle Demand Intelligence

Interactive analytics app for hourly bike-share demand: EDA, Linear Regression estimates, scenario comparison, and a cited RAG assistant — with a React + Recharts dashboard and FastAPI backend.

## Problem

Bike-share operators need to see how hour, weather, season, holidays, and working days change rental demand, estimate a historical scenario, and ask grounded mobility questions without inventing numbers.

## Solution

CampusCycle cleans the UCI hourly Capital Bikeshare dataset with Pandas/NumPy, exposes live analytics and prediction APIs via FastAPI, and ships a React dashboard. A LangChain + FAISS assistant routes numeric questions to analytics functions and cites public documents for knowledge questions. Groq is used when `GROQ_API_KEY` is set.

## Links

- GitHub: https://github.com/abaidurrehman680/campuscycle
- Live frontend: pending. Render did not create `campuscycle-ui`.
- Live backend: pending. Render did not create `campuscycle-api`.
- LinkedIn: https://www.linkedin.com/feed/update/urn:li:share:7542565682270502912/

Render live URLs are not available yet. The Render workspace billing status is `PAYMENT_METHOD_REQUIRED`, and Blueprint, free web service, and static site creation all stopped at a card verification prompt. No payment card was added, so no `onrender.com` URL was issued. Do not treat guessed hostnames such as `campuscycle-api.onrender.com` or `campuscycle-ui.onrender.com` as this project's live app.

## Features

- KPI cards with date range, season, weather, working-day, holiday, year, and hour filters
- Hourly, seasonal, weekday, weather, holiday, temperature, and heatmap charts
- Searchable/sortable hourly records, data definitions, and CSV export
- Predictions page with metrics, holdout chart, and limitations
- Scenario simulator that compares two cases side by side
- Linear Regression vs hour+working-day baseline, with Random Forest comparison
- RAG assistant with source citations and analytics routing for totals
- Sidebar navigation, dark/light mode, loading/empty/error/wake-up states
- Pytest, Docker Compose, and Render-ready config

## Dataset

- **Name:** Bike Sharing Dataset (UCI) / Bike Sharing Demand (Kaggle family)
- **UCI:** https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset
- **Kaggle:** https://www.kaggle.com/c/bike-sharing-demand
- Coverage: Capital Bikeshare, Washington D.C., 2011–2012, 17,379 hourly rows
- Helper: `backend/scripts/download_data.py`
- Dictionary: `docs/data_dictionary.md`
- Cleaning notes: `docs/cleaning_decisions.md`

The complete UCI `hour.csv` is used because Kaggle `train.csv` only covers part of each month. If you later place Kaggle `train.csv` in `backend/data/raw/`, the cleaner maps its columns. Check Kaggle rules before putting competition files in a public repo.

## Architecture

```
React dashboard  -->  FastAPI
                         |-- analytics filters / charts / CSV
                         |-- Linear Regression predict + compare
                         |-- RAG: classify -> analytics or retrieve -> cite
Cleaned CSV  -->  KPIs, EDA figures, trained model
```

## Tech stack

| Layer | Tools |
|-------|--------|
| Data / EDA | Python, Pandas, NumPy, Matplotlib, Seaborn, Jupyter |
| ML | Scikit-learn Linear Regression, Random Forest comparison |
| RAG | LangChain, FAISS, optional LangGraph routing, Groq |
| API | FastAPI, Uvicorn, Pytest |
| UI | React (Vite), React Router, Recharts |
| Ops | Docker, Docker Compose, Render |

## Project structure

```
campuscycle/
  backend/          # FastAPI, data, models, notebooks, rag_docs, tests
  frontend/         # React dashboard
  docs/             # dictionary, report, viva notes, figures
  docker-compose.yml
  .env.example
```

## Quick start (local)

### 1. Environment

```bash
cd "tool project/campuscycle"
cp .env.example .env
# Optional: GROQ_API_KEY=... from https://console.groq.com
```

### 2. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python scripts/download_data.py
python scripts/train_model.py
python scripts/generate_eda.py
PYTHONPATH=. python scripts/build_rag_index.py

PYTHONPATH=. uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 3. Frontend

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open http://localhost:5173

### 4. Tests

```bash
cd backend
PYTHONPATH=. .venv/bin/pytest -q
```

### 5. Docker Compose

```bash
docker compose up --build
```

## Screenshots

| Page | Preview |
|------|---------|
| Overview | ![Overview](docs/screenshots/overview.png) |
| Explore | ![Explore](docs/screenshots/explore.png) |
| Insights | ![Insights](docs/screenshots/insights.png) |
| Predictions | ![Predictions](docs/screenshots/predict.png) |
| Scenario | ![Scenario](docs/screenshots/scenario.png) |
| Assistant | ![Assistant](docs/screenshots/assistant.png) |
| About | ![About](docs/screenshots/about.png) |

## EDA notebook

`backend/notebooks/eda_campuscycle.ipynb` plus 15 figures in `docs/figures/`.

## ML results

Holdout metrics on the original count scale:

| Model | MAE | RMSE | R² |
|-------|-----|------|----|
| Hour + working-day baseline | 101.55 | 144.92 | 0.568 |
| Linear Regression (served) | 98.69 | 133.82 | 0.632 |
| Log1p Linear Regression | 80.38 | 117.38 | 0.717 |
| Random Forest (comparison) | 66.48 | 97.08 | 0.806 |

- **Target:** hourly rental count `cnt`
- **Features:** season, month, hour, weekday, weather, year, holiday, working day, temp, atemp, humidity, windspeed
- **Excluded (leakage):** `casual`, `registered`
- **Split:** chronological 80/20
- Linear Regression underfits sharp commute peaks. See `docs/figures/ml_error_by_hour.png`.

## RAG notes

- Public sources live in `backend/rag_docs/` with name, URL, and licence
- Numeric questions such as “How many total rentals are in 2012?” are answered by analytics functions
- Embeddings: hosted API if `GEMINI_API_KEY` / `GOOGLE_API_KEY` is set; otherwise local MiniLM
- LLM: Groq `llama-3.1-8b-instant` when `GROQ_API_KEY` is set

## API overview

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/health` | Health check |
| GET | `/api/kpis` | Filtered KPIs |
| GET | `/api/filters` | Filter options |
| GET | `/api/charts/{name}` | Chart series |
| GET | `/api/records` | Paginated, searchable table |
| GET | `/api/export` | CSV export |
| POST | `/api/predict` | One scenario estimate |
| POST | `/api/predict/compare` | Compare two scenarios |
| GET | `/api/model/metrics` | Model evaluation |
| POST | `/api/rag/ask` | RAG Q&A |

Shared analytics filters: `date_from`, `date_to`, `season`, `weather`, `workingday`, `holiday`, `year`, `hour`.

## Deploy on Render

The public GitHub repository is https://github.com/abaidurrehman680/campuscycle. Live Render URLs are still pending because this Render workspace requires a payment method before it will create the free services.

### Backend (Web Service)

1. Use the public repo https://github.com/abaidurrehman680/campuscycle.
2. Open https://dashboard.render.com and click **New +** → **Web Service**.
3. Connect the repo. Set **Root Directory** to `backend` if the repo root is `campuscycle`.
4. Runtime: **Docker**. Dockerfile path: `Dockerfile`.
5. Instance: Free is enough for a demo, but the first request can sleep.
6. Environment:
   - `GROQ_API_KEY` = your key (optional)
   - `GEMINI_API_KEY` = optional hosted embeddings
   - `CORS_ORIGINS` = `https://YOUR-FRONTEND.onrender.com`
   - `CORS_ALLOW_ALL` = `false`
7. Create the service and wait until `/api/health` returns `{"status":"ok"}`.

### Frontend (Static Site)

1. Click **New +** → **Static Site**.
2. Root Directory: `frontend`.
3. Build Command: `npm install && npm run build`
4. Publish Directory: `dist`
5. Environment: `VITE_API_URL=https://YOUR-BACKEND.onrender.com`
6. Redirects/Rewrites: Source `/*` → Destination `/index.html` → Action **Rewrite** (SPA).
7. Open the static URL and confirm Overview KPIs load from the live API.

### After deploy

When Render issues real service URLs, replace the pending notes in this README and `docs/linkedin_draft.md` with those exact links. Do not invent `onrender.com` hostnames. Screenshots of Overview, Explore, Predictions, Scenario, and Assistant are already in `docs/screenshots/`.

## Limitations

- Historical 2011–2012 citywide demand, not live station inventory
- Linear Regression underfits commute peaks
- Scenario values are model estimates, not an operations forecast
- Free Render services sleep and can show the wake-up banner

## LinkedIn post draft

See `docs/linkedin_draft.md`.

## Academic note

Be ready to explain cleaning decisions, leakage prevention, chronological splitting, API wiring, and RAG citations. Viva prep: `docs/VIVA_NOTES.md`. Report: `docs/report.md`.
