from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    season: int = Field(..., ge=1, le=4)
    mnth: int = Field(..., ge=1, le=12)
    hr: int = Field(..., ge=0, le=23)
    weekday: int = Field(..., ge=0, le=6)
    weathersit: int = Field(..., ge=1, le=4)
    year: int = Field(..., ge=2011, le=2012)
    holiday: int = Field(..., ge=0, le=1)
    workingday: int = Field(..., ge=0, le=1)
    temp_c: float = Field(..., ge=-10, le=45)
    atemp_c: Optional[float] = Field(None, ge=-16, le=55)
    humidity_pct: float = Field(..., ge=0, le=100)
    windspeed: float = Field(..., ge=0, le=70)


class PredictResponse(BaseModel):
    predicted_rentals: float
    unit: str = "bikes per hour"
    model_metrics: dict[str, Any]
    limitation: str


class CompareRequest(BaseModel):
    scenario_a: PredictRequest
    scenario_b: PredictRequest


class CompareResponse(BaseModel):
    scenario_a: PredictResponse
    scenario_b: PredictResponse
    difference: float
    note: str


class RagAskRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=1000)


class RagSource(BaseModel):
    title: str
    snippet: str
    score: Optional[float] = None


class RagAskResponse(BaseModel):
    answer: str
    sources: list[RagSource]
