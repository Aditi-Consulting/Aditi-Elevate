import json
from pathlib import Path

import joblib
import numpy as np

from app.config import MODEL_PATH, METADATA_PATH, WINDOW_SIZE


class TemperaturePredictor:
    def __init__(self):
        self.model = None
        self.metadata = None

    @property
    def is_loaded(self) -> bool:
        return self.model is not None

    def load(self) -> None:
        if self.is_loaded:
            return

        if not MODEL_PATH.exists() or not METADATA_PATH.exists():
            raise FileNotFoundError(
                "Model artifacts are missing. Run `python train.py` first."
            )

        self.model = joblib.load(MODEL_PATH)
        with METADATA_PATH.open("r", encoding="utf-8") as file:
            self.metadata = json.load(file)

    def predict(self, temperatures: list[float]) -> float:
        self.load()

        if len(temperatures) != WINDOW_SIZE:
            raise ValueError(f"Exactly {WINDOW_SIZE} temperatures are required.")

        values = np.asarray(temperatures, dtype=float)
        # Feature engineering must match train.py exactly.
        features = {
            "lag_1": values[-1],
            "lag_2": values[-2],
            "lag_3": values[-3],
            "lag_4": values[-4],
            "lag_5": values[-5],
            "lag_6": values[-6],
            "lag_7": values[-7],
            "mean_7": values.mean(),
            "std_7": values.std(ddof=0),
            "min_7": values.min(),
            "max_7": values.max(),
        }
        import pandas as pd
        X = pd.DataFrame([features])
        return float(self.model.predict(X)[0])


predictor = TemperaturePredictor()
