from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.models.schemas import RagAskRequest, RagAskResponse, RagSource
from app.services.rag import ask, status

router = APIRouter(prefix="/api/rag", tags=["rag"])


@router.post("/ask", response_model=RagAskResponse)
def rag_ask(body: RagAskRequest):
    try:
        result = ask(body.question)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    sources = [RagSource(**{k: s.get(k) for k in ("title", "snippet", "score")}) for s in result.get("sources", [])]
    return RagAskResponse(answer=result["answer"], sources=sources)


@router.get("/status")
def rag_status():
    return status()
