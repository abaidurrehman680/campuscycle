#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -f data/processed/bike_cleaned.csv ]; then
  python scripts/download_data.py
fi
if [ ! -f models/demand_lr.joblib ]; then
  python scripts/train_model.py
fi
if [ ! -f rag_index/index.faiss ] || [ "${EMBEDDING_BACKEND:-}" = "tfidf" ]; then
  PYTHONPATH=. python scripts/build_rag_index.py
fi
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
