from __future__ import annotations

import json
from pathlib import Path

from train_model import FEATURES

ROOT = Path(__file__).resolve().parents[1]


def test_casual_and_registered_are_not_model_features():
    assert "casual" not in FEATURES
    assert "registered" not in FEATURES
    assert "cnt" not in FEATURES


def test_saved_meta_excludes_leakage_columns():
    meta_path = ROOT / "models" / "model_meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    features = meta["metrics"]["features"]
    assert "casual" not in features
    assert "registered" not in features
