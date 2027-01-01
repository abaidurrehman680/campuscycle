from __future__ import annotations

import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, TypedDict

ROOT = Path(__file__).resolve().parents[2]
DOCS_DIR = ROOT / "rag_docs"


def _index_dir() -> Path:
    """Keep the FAISS files writable on read-only hosts such as Vercel."""
    override = os.getenv("RAG_INDEX_DIR", "").strip()
    if override:
        return Path(override)
    bundled = ROOT / "rag_index"
    if (bundled / "index.faiss").exists():
        return bundled
    if os.getenv("VERCEL"):
        return Path("/tmp/campuscycle_rag_index")
    return bundled


INDEX_DIR = _index_dir()

NUMERIC_HINTS = (
    "how many",
    "total rental",
    "total rides",
    "average rental",
    "avg rental",
    "peak hour",
    "kpi",
    "rentals in",
    "how much demand",
    "record count",
)


class TfidfEmbeddings:
    """Lightweight embeddings for small free hosts that cannot load PyTorch."""

    def __init__(self) -> None:
        from sklearn.feature_extraction.text import TfidfVectorizer

        self.vectorizer = TfidfVectorizer(max_features=512, ngram_range=(1, 2))
        self._fitted = False

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        import joblib

        matrix = self.vectorizer.fit_transform(texts)
        self._fitted = True
        INDEX_DIR.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.vectorizer, INDEX_DIR / "tfidf.joblib")
        return matrix.toarray().astype("float32").tolist()

    def embed_query(self, text: str) -> list[float]:
        import joblib

        if not self._fitted:
            path = INDEX_DIR / "tfidf.joblib"
            if not path.exists():
                raise RuntimeError("TF-IDF embeddings are not fitted yet")
            self.vectorizer = joblib.load(path)
            self._fitted = True
        return self.vectorizer.transform([text]).toarray().astype("float32")[0].tolist()

    def __call__(self, text: str) -> list[float]:
        return self.embed_query(text)


def embedding_backend() -> str:
    forced = os.getenv("EMBEDDING_BACKEND", "").strip().lower()
    if forced:
        return forced
    if os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"):
        return "google"
    try:
        import sentence_transformers  # noqa: F401

        return "minilm"
    except Exception:
        return "tfidf"


def _xai_api_key() -> str:
    return (os.getenv("XAI_API_KEY") or os.getenv("GROK_API_KEY") or "").strip()


def status() -> dict[str, Any]:
    groq = bool(os.getenv("GROQ_API_KEY"))
    xai = bool(_xai_api_key())
    hosted = bool(os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY") or os.getenv("HF_API_TOKEN"))
    index_ready = (INDEX_DIR / "index.faiss").exists()
    docs = list(DOCS_DIR.glob("*.md")) if DOCS_DIR.exists() else []
    return {
        "groq_configured": groq,
        "xai_configured": xai,
        "llm_provider": "xai" if xai else ("groq" if groq else "retrieval"),
        "hosted_embeddings": hosted,
        "embedding_backend": embedding_backend(),
        "index_ready": index_ready,
        "doc_count": len(docs),
        "docs_dir": str(DOCS_DIR),
    }


def _embeddings():
    """Use hosted embeddings when a key exists; MiniLM locally; TF-IDF on small hosts."""
    backend = embedding_backend()
    google_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if backend == "google" and google_key:
        try:
            from langchain_google_genai import GoogleGenerativeAIEmbeddings

            return GoogleGenerativeAIEmbeddings(
                model=os.getenv("EMBEDDING_MODEL", "models/embedding-001"),
                google_api_key=google_key,
            )
        except Exception:
            pass
    if backend == "tfidf":
        return TfidfEmbeddings()
    from langchain_huggingface import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


@lru_cache(maxsize=1)
def _get_vectorstore():
    from langchain_community.vectorstores import FAISS

    embeddings = _embeddings()
    index_file = INDEX_DIR / "index.faiss"
    backend = embedding_backend()
    tfidf_ready = (INDEX_DIR / "tfidf.joblib").exists()
    if index_file.exists() and (backend != "tfidf" or tfidf_ready):
        try:
            return FAISS.load_local(
                str(INDEX_DIR),
                embeddings,
                allow_dangerous_deserialization=True,
            )
        except Exception:
            pass
    return _build_index(embeddings)


def _build_index(embeddings=None):
    from langchain_community.vectorstores import FAISS
    from langchain_core.documents import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    if embeddings is None:
        embeddings = _embeddings()
    if not DOCS_DIR.exists():
        raise FileNotFoundError(f"RAG docs missing at {DOCS_DIR}")

    docs = []
    for path in sorted(DOCS_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        docs.append(Document(page_content=text, metadata={"source": path.name, "title": path.stem}))
    if not docs:
        raise FileNotFoundError("No markdown documents found in rag_docs/")

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
    chunks = splitter.split_documents(docs)
    vs = FAISS.from_documents(chunks, embeddings)
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    vs.save_local(str(INDEX_DIR))
    return vs


def build_index() -> dict[str, Any]:
    _get_vectorstore.cache_clear()
    vs = _build_index()
    return {"status": "ok", "chunks": vs.index.ntotal}


def classify_question(question: str) -> str:
    q = question.lower()
    if any(h in q for h in NUMERIC_HINTS) or re.search(r"\b(2011|2012)\b", q):
        return "analytics"
    return "knowledge"


def analytics_answer(question: str) -> dict[str, Any]:
    from app.services.data import compute_kpis, load_rides

    df = load_rides()
    q = question.lower()
    if "2011" in q:
        df = df[df["year"] == 2011]
    elif "2012" in q:
        df = df[df["year"] == 2012]
    if "winter" in q:
        df = df[df["season_name"] == "Winter"]
    elif "spring" in q:
        df = df[df["season_name"] == "Spring"]
    elif "summer" in q:
        df = df[df["season_name"] == "Summer"]
    elif "fall" in q:
        df = df[df["season_name"] == "Fall"]
    kpis = compute_kpis(df)
    extra = ""
    if "working" in q or "weekend" in q:
        means = df.groupby("workingday")["cnt"].mean()
        extra = (
            f" Working-day average: {means.get(1, 0):.1f} rentals/hour. "
            f"Weekend/holiday average: {means.get(0, 0):.1f} rentals/hour."
        )
    if "holiday" in q:
        hol = df.groupby("holiday")["cnt"].mean()
        extra += (
            f" Holiday average: {hol.get(1, 0):.1f}. Non-holiday average: {hol.get(0, 0):.1f}."
        )
    answer = (
        "These figures come from the CampusCycle analytics functions, not from the language model. "
        f"Records: {kpis.get('records')}. Total rentals: {kpis.get('total_rentals')}. "
        f"Average per hour: {kpis.get('avg_hourly')}. Average per day: {kpis.get('avg_daily')}. "
        f"Peak hour: {kpis.get('peak_hour')}:00. "
        f"Date coverage: {kpis.get('date_from')} to {kpis.get('date_to')}."
        f"{extra}"
    )
    sources = [
        {
            "title": "CampusCycle analytics API",
            "snippet": "KPI values computed from the cleaned hourly dataset.",
            "score": None,
        }
    ]
    return {"answer": answer, "sources": sources, "route": "analytics"}


def _clean_snippet(text: str, limit: int = 320) -> str:
    cleaned = (
        text.replace("#", " ")
        .replace("*", " ")
        .replace("`", "")
        .replace("\n", " ")
    )
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > limit:
        cleaned = cleaned[: limit - 3] + "..."
    return cleaned


def retrieve(question: str) -> tuple[list[dict[str, Any]], str]:
    vs = _get_vectorstore()
    retrieved = vs.similarity_search_with_score(question, k=6)
    sources = []
    context_parts = []
    seen = set()
    for doc, score in retrieved:
        title = doc.metadata.get("title") or doc.metadata.get("source") or "document"
        key = (str(title), doc.page_content[:80])
        if key in seen:
            continue
        seen.add(key)
        snippet = _clean_snippet(doc.page_content)
        sources.append({"title": str(title), "snippet": snippet, "score": float(score) if score is not None else None})
        context_parts.append(f"[{title}]\n{doc.page_content}")
        if len(sources) >= 4:
            break
    return sources, "\n\n---\n\n".join(context_parts)


def evidence_ok(sources: list[dict[str, Any]]) -> bool:
    """Accept retrieved documents whenever the knowledge base returned a match."""
    return bool(sources)


class RagState(TypedDict, total=False):
    question: str
    route: str
    answer: str
    sources: list
    context: str


def _run_graph(question: str) -> dict[str, Any] | None:
    """LangGraph routing when the package is available; otherwise return None."""
    try:
        from langgraph.graph import END, StateGraph
    except Exception:
        return None

    def classify_node(state: RagState) -> RagState:
        return {**state, "route": classify_question(state["question"])}

    def analytics_node(state: RagState) -> RagState:
        result = analytics_answer(state["question"])
        return {**state, **result}

    def retrieve_node(state: RagState) -> RagState:
        sources, context = retrieve(state["question"])
        return {**state, "sources": sources, "context": context}

    def evidence_node(state: RagState) -> RagState:
        if not evidence_ok(state.get("sources") or []):
            return {
                **state,
                "route": "retrieval",
                "answer": (
                    "CampusCycle could not retrieve a matching knowledge document for that question. "
                    "Please ask about bike-share demand, weather, commuting, the dataset, or the model."
                ),
            }
        return state

    def respond_node(state: RagState) -> RagState:
        if state.get("answer"):
            return state
        return {**state, **_knowledge_answer(state["question"], state.get("sources") or [], state.get("context") or "")}

    try:
        graph = StateGraph(RagState)
        graph.add_node("classify", classify_node)
        graph.add_node("analytics", analytics_node)
        graph.add_node("retrieve", retrieve_node)
        graph.add_node("evidence", evidence_node)
        graph.add_node("respond", respond_node)
        graph.set_entry_point("classify")
        graph.add_conditional_edges(
            "classify",
            lambda s: "analytics" if s.get("route") == "analytics" else "retrieve",
            {"analytics": "analytics", "retrieve": "retrieve"},
        )
        graph.add_edge("analytics", END)
        graph.add_edge("retrieve", "evidence")
        graph.add_edge("evidence", "respond")
        graph.add_edge("respond", END)
        compiled = graph.compile()
        result = compiled.invoke({"question": question})
    except Exception:
        return None
    return {
        "answer": result.get("answer", ""),
        "sources": result.get("sources") or [],
        "route": result.get("route"),
    }


def _compose_retrieval_answer(question: str, sources: list[dict[str, Any]]) -> str:
    """Turn retrieved passages into a short English answer with source titles."""
    usable = [s for s in sources if s.get("snippet")]
    if not usable:
        return (
            "CampusCycle retrieved no readable passage for that question. "
            "Please ask about bike-share demand, weather, commuting, the dataset, or the model."
        )
    lead = usable[0]
    extra = usable[1:3]
    parts = [
        f"Based on the CampusCycle knowledge documents, here is a grounded answer to: {question.strip()}",
        f"{lead['title']}: {lead['snippet']}",
    ]
    for item in extra:
        parts.append(f"{item['title']}: {item['snippet']}")
    cited = ", ".join(s["title"] for s in usable[:3])
    parts.append(
        "These points come from the cited sources "
        f"({cited}). Exact rental totals are calculated by the analytics functions, not guessed by the assistant."
    )
    return " ".join(parts)


def _llm_answer_text(question: str, context: str, system: str) -> str | None:
    """Call Grok/xAI first, then Groq if that key is the only one available."""
    xai_key = _xai_api_key()
    groq_key = (os.getenv("GROQ_API_KEY") or "").strip()
    user_prompt = f"Context:\n{context}\n\nQuestion: {question}\n\nAnswer with citations."
    if xai_key:
        import httpx

        response = httpx.post(
            os.getenv("XAI_API_BASE", "https://api.x.ai/v1").rstrip("/") + "/chat/completions",
            headers={"Authorization": f"Bearer {xai_key}", "Content-Type": "application/json"},
            json={
                "model": os.getenv("XAI_MODEL", "grok-4.7"),
                "temperature": 0.2,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user_prompt},
                ],
            },
            timeout=30.0,
        )
        response.raise_for_status()
        payload = response.json()
        return (((payload.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
    if groq_key:
        from langchain_core.messages import HumanMessage, SystemMessage
        from langchain_groq import ChatGroq

        llm = ChatGroq(
            model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
            temperature=0.2,
            api_key=groq_key,
        )
        response = llm.invoke([SystemMessage(content=system), HumanMessage(content=user_prompt)])
        return (response.content or "").strip()
    return None


def _knowledge_answer(question: str, sources: list[dict[str, Any]], context: str) -> dict[str, Any]:
    system = (
        "You are CampusCycle's bicycle-sharing knowledge assistant. "
        "Answer in clear English using only the provided context. "
        "Do NOT invent numeric totals. Cite source titles in brackets. Keep answers concise. "
        "If a detail is missing from the context, say which related facts the sources do provide."
    )
    try:
        answer = _llm_answer_text(question, context, system)
    except Exception:
        answer = None
        fallback_route = "error_fallback"
    else:
        fallback_route = "retrieval"
    if not answer:
        return {
            "answer": _compose_retrieval_answer(question, sources),
            "sources": sources,
            "route": fallback_route,
        }
    lowered = answer.lower()
    if "enough evidence" in lowered or "insufficient evidence" in lowered:
        answer = _compose_retrieval_answer(question, sources)
        return {"answer": answer, "sources": sources, "route": "retrieval"}
    return {"answer": answer, "sources": sources, "route": "knowledge"}


def ask(question: str) -> dict[str, Any]:
    graphed = _run_graph(question)
    if graphed is not None:
        return graphed

    route = classify_question(question)
    if route == "analytics":
        return analytics_answer(question)

    sources, context = retrieve(question)
    if not evidence_ok(sources):
        return {
            "answer": (
                "CampusCycle could not retrieve a matching knowledge document for that question. "
                "Please ask about bike-share demand, weather, commuting, the dataset, or the model."
            ),
            "sources": sources,
            "route": "retrieval",
        }

    return _knowledge_answer(question, sources, context)
