from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.models.schemas import CompareRequest, CompareResponse, PredictRequest, PredictResponse
from app.services.ml import holdout_sample, load_meta, predict_demand

router = APIRouter(prefix="/api", tags=["predict"])


@router.get("/model/metrics")
def model_metrics():
    try:
        return load_meta()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/model/options")
def model_options():
    try:
        meta = load_meta()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return meta.get("options", {})


@router.get("/model/holdout")
def model_holdout():
    try:
        return {"items": holdout_sample()}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/predict", response_model=PredictResponse)
def predict(body: PredictRequest):
    try:
        result = predict_demand(body.model_dump())
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return PredictResponse(**result)


@router.post("/predict/compare", response_model=CompareResponse)
def predict_compare(body: CompareRequest):
    try:
        a = predict_demand(body.scenario_a.model_dump())
        b = predict_demand(body.scenario_b.model_dump())
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return CompareResponse(
        scenario_a=PredictResponse(**a),
        scenario_b=PredictResponse(**b),
        difference=round(a["predicted_rentals"] - b["predicted_rentals"], 1),
        note="Both values are Linear Regression estimates, not a live operational forecast.",
    )
