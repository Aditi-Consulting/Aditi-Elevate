
from contextlib import asynccontextmanager
from pathlib import Path

import numpy as np
import torch
import joblib

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from model import EnergyRNN


BASE_DIR = Path(__file__).resolve().parent
ARTIFACT_DIR = BASE_DIR / "artifacts"

SEQUENCE_LENGTH = 60

model = None
scaler = None


@asynccontextmanager
async def lifespan(app: FastAPI):

    global model, scaler

    device = torch.device("cpu")

    model = EnergyRNN()

    model.load_state_dict(
        torch.load(
            ARTIFACT_DIR / "model.pth",
            map_location=device,
            weights_only=True
        )
    )

    model.eval()

    scaler = joblib.load(
        ARTIFACT_DIR / "scaler.pkl"
    )

    yield


app = FastAPI(
    title="Energy Consumption Forecast API",
    description="Predicts the next energy consumption value using an RNN.",
    version="1.0.0",
    lifespan=lifespan
)


class PredictionRequest(BaseModel):

    history: list[float]


class PredictionResponse(BaseModel):

    predicted_consumption: float
    unit: str
    forecast_horizon: str


@app.get("/")
def home():

    return {
        "message": "Energy Forecasting API is running"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy" if model is not None else "not ready",
        "model_loaded": model is not None,
        "scaler_loaded": scaler is not None
    }


@app.post(
    "/predict",
    response_model=PredictionResponse
)
def predict_energy(request: PredictionRequest):

    if len(request.history) != SEQUENCE_LENGTH:

        raise HTTPException(
            status_code=400,
            detail="Exactly 60 historical readings are required."
        )

    if not np.isfinite(request.history).all():

        raise HTTPException(
            status_code=400,
            detail="Historical readings must be finite numbers."
        )

    if any(value < 0 for value in request.history):

        raise HTTPException(
            status_code=400,
            detail="Energy consumption cannot be negative."
        )

    # Convert input into numpy array
    values = np.array(
        request.history
    ).reshape(-1, 1)

    # Apply the same scaler used during training
    scaled_values = scaler.transform(values)

    # Convert to PyTorch tensor
    X = torch.tensor(
        scaled_values,
        dtype=torch.float32
    ).unsqueeze(0)

    # Predict
    with torch.no_grad():

        prediction = model(X).numpy()

    # Convert prediction back to Wh
    prediction = scaler.inverse_transform(
        prediction
    )

    return PredictionResponse(
        predicted_consumption=round(
            float(prediction[0][0]), 2
        ),
        unit="Wh",
        forecast_horizon="10 minutes"
    )
