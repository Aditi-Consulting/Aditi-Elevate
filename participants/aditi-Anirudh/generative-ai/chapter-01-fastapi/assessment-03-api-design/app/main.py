import logging
import math

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from app.config import MIN_TEMPERATURE, MAX_TEMPERATURE, WINDOW_SIZE
from app.model_service import predictor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="ML Temperature Prediction API",
    description=(
        "Traditional machine-learning API that predicts the next day's "
        "Delhi mean temperature from the previous seven daily observations."
    ),
    version="1.0.0",
)


class PredictionRequest(BaseModel):
    temperatures: list[float] = Field(
        ...,
        min_length=WINDOW_SIZE,
        max_length=WINDOW_SIZE,
        examples=[[20.1, 21.0, 22.3, 23.1, 24.0, 23.5, 25.2]],
        description="Exactly seven previous daily mean temperatures in Celsius, oldest first.",
    )

    @field_validator("temperatures")
    @classmethod
    def validate_temperatures(cls, values):
        for value in values:
            if not math.isfinite(value):
                raise ValueError("Temperatures must be finite numbers.")
            if not MIN_TEMPERATURE <= value <= MAX_TEMPERATURE:
                raise ValueError(
                    f"Each temperature must be between {MIN_TEMPERATURE} and {MAX_TEMPERATURE} °C."
                )
        return values


class PredictionResponse(BaseModel):
    predicted_temperature: float
    unit: str = "celsius"
    forecast: str = "next_day"


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "service": "ML Temperature Prediction API",
        "model_loaded": predictor.is_loaded,
    }


@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
def predict_temperature(request: PredictionRequest):
    try:
        prediction = predictor.predict(request.temperatures)
        return PredictionResponse(predicted_temperature=round(prediction, 2))
    except FileNotFoundError as exc:
        logger.warning("Prediction model unavailable: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception:
        logger.exception("Prediction failed")
        raise HTTPException(status_code=500, detail="Internal prediction error.")
