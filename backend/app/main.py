from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from app.api import analytics, predict, rag  # noqa: E402

app = FastAPI(
    title="CampusCycle API",
    description="Smart Bicycle Demand Intelligence — analytics, ML predictions, and RAG assistant",
    version="1.0.0",
)

origins = [
    o.strip()
    for o in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173",
    ).split(",")
    if o.strip()
]

allow_all = os.getenv("CORS_ALLOW_ALL", "true").lower() == "true"
allow_origins = ["*"] if allow_all else origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=not allow_all,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analytics.router)
app.include_router(predict.router)
app.include_router(rag.router)


@app.get("/")
def root():
    return {
        "name": "CampusCycle",
        "docs": "/docs",
        "health": "/api/health",
    }
