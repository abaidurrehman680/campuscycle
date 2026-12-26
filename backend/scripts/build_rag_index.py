"""Build FAISS index from rag_docs/."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.services.rag import build_index  # noqa: E402


def main() -> int:
    result = build_index()
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
