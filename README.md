# CampusCycle — Smart Bicycle Demand Intelligence

Interactive analytics app for hourly bike-share demand: EDA, Linear Regression estimates, scenario comparison, and a cited RAG assistant — with a React + Recharts dashboard and FastAPI backend.

## Team

This is a joint semester project. Both members built CampusCycle together and share responsibility for the complete solution.

| Member | Roll number |
|--------|-------------|
| Abaid Ur Rehman | MSDSF26M011 |
| Haris Munir | MSDSF26M025 |

Abaid Ur Rehman (MSDSF26M011) and Haris Munir (MSDSF26M025) built CampusCycle together. Their shared work covers data cleaning, EDA, Linear Regression, the FastAPI backend, the React dashboard, the cited RAG assistant, documentation, and viva preparation. Both members can explain the full application.

GitHub commits currently visible on this repository are from Abaid Ur Rehman's account. Haris Munir's GitHub username is `MuhammadHaris2569`. A collaborator invite was sent so he can commit from his own account. No commit was created in his name. Haris Munir's contribution is documented in this README and in `docs/report.md`.

## Problem

Bike-share operators need to see how hour, weather, season, holidays, and working days change rental demand, estimate a historical scenario, and ask grounded mobility questions without inventing numbers.

## Solution

CampusCycle cleans the UCI hourly Capital Bikeshare dataset with Pandas/NumPy, exposes live analytics and prediction APIs via FastAPI, and ships a React dashboard. A LangChain + FAISS assistant routes numeric questions to analytics functions and cites public documents for knowledge questions. Grok is used when `XAI_API_KEY` is set.

## Links

- GitHub: https://github.com/abaidurrehman680/campuscycle
- Live frontend: https://campuscycle-ui.vercel.app
- Live backend: https://campuscycle-api.vercel.app
- API docs: https://campuscycle-api.vercel.app/docs
- LinkedIn: https://www.linkedin.com/feed/update/urn:li:activity:7544784960637915136/

The live app is deployed on Vercel. Render required a payment method before services could be created, so Vercel was used instead. No payment card was added.

## Features

- KPI cards with date range, season, weather, working-day, holiday, year, and hour filters
- Hourly, seasonal, weekday, weather, holiday, temperature, and heatmap charts
- Searchable/sortable hourly records, data definitions, and CSV export
- Predictions page with metrics, holdout chart, and limitations
- Scenario simulator that compares two cases side by side
- Linear Regression vs hour+working-day baseline, with Random Forest comparison
- RAG assistant with source citations and analytics routing for totals
- Sidebar navigation, dark/light mode, loading/empty/error/wake-up states
- Pytest, Docker Compose, and Vercel deploy config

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
| RAG | LangChain, FAISS, optional LangGraph routing, Grok / xAI |
| API | FastAPI, Uvicorn, Pytest |
| UI | React (Vite), React Router, Recharts |
| Ops | Docker, Docker Compose, Vercel |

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
# Optional: XAI_API_KEY=... from https://console.x.ai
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

Fresh Linear Regression metrics from the latest chronological 80/20 run: train MAE 63.88, RMSE 90.43, R² 0.707; test MAE 98.69, RMSE 133.82, R² 0.632.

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
- Embeddings: hosted API if `GEMINI_API_KEY` / `GOOGLE_API_KEY` is set; otherwise TF-IDF on the live Vercel host, or local MiniLM when that package is installed
- LLM: Grok `grok-4.7` when `XAI_API_KEY` is set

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

## Deploy on Vercel

The public GitHub repository is https://github.com/abaidurrehman680/campuscycle. The live services are:

- Frontend: https://campuscycle-ui.vercel.app
- Backend: https://campuscycle-api.vercel.app

Vercel Hobby hosts both apps without a payment card. Render required a payment method, so Vercel was used instead.

### Backend (FastAPI)

1. Create a Vercel project from `backend/`.
2. Framework preset: FastAPI. Python 3.12 is set in `backend/.python-version`.
3. Install production packages from `backend/requirements-prod.txt` so the function stays under the Hobby Python bundle limit.
4. Environment:
   - `EMBEDDING_BACKEND` = `tfidf`
   - `CORS_ALLOW_ALL` = `true`
   - `XAI_API_KEY` = your key (optional)
5. Confirm `https://campuscycle-api.vercel.app/api/health` returns `{"status":"ok"}`.

### Frontend (Vite)

1. Create a Vercel project from `frontend/`.
2. Framework preset: Vite. Build command: `npm run build`. Output directory: `dist`.
3. `frontend/vercel.json` rewrites SPA routes to `index.html`.
4. Environment: `VITE_API_URL=https://campuscycle-api.vercel.app`
5. Open https://campuscycle-ui.vercel.app and confirm Overview KPIs load from the live API.

### After deploy

Use the exact Vercel URLs above. Screenshots of Overview, Explore, Predictions, Scenario, and Assistant are already in `docs/screenshots/`.

## Limitations

- Historical 2011–2012 citywide demand, not live station inventory
- Linear Regression underfits commute peaks
- Scenario values are model estimates, not an operations forecast
- The live Vercel API uses TF-IDF embeddings and retrieval fallback unless `XAI_API_KEY` is set
- Render required a payment method, so the live app is hosted on Vercel

## LinkedIn post draft

See `docs/linkedin_draft.md`.

## Academic note

Be ready to explain cleaning decisions, leakage prevention, chronological splitting, API wiring, and RAG citations. Viva prep: `docs/VIVA_NOTES.md`. Report: `docs/report.md`.
