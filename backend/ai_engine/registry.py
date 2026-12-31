"""Lazy singleton ML model registry for Django runtime."""
import json
from pathlib import Path

import joblib
from django.conf import settings


class ModelRegistry:
    _cache: dict = {}
    _metrics: dict | None = None

    @classmethod
    def models_dir(cls) -> Path:
        return Path(settings.AI_MODELS_DIR)

    @classmethod
    def get_artifact(cls, name: str):
        if name not in cls._cache:
            path = cls.models_dir() / f"{name}.pkl"
            if not path.exists():
                return None
            cls._cache[name] = joblib.load(path)
        return cls._cache[name]

    @classmethod
    def get_metrics(cls) -> dict:
        if cls._metrics is None:
            path = cls.models_dir() / "metrics.json"
            if path.exists():
                with open(path, encoding="utf-8") as fh:
                    cls._metrics = json.load(fh)
            else:
                cls._metrics = {"models": {}}
        return cls._metrics

    @classmethod
    def status(cls) -> dict:
        expected = [
            "battery_health",
            "range_predictor",
            "fault_classifier",
            "driver_classifier",
            "charging_duration",
        ]
        loaded = {}
        for name in expected:
            loaded[name] = (cls.models_dir() / f"{name}.pkl").exists()
        return {"all_loaded": all(loaded.values()), "models": loaded}
