import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.model_service import predictor

client = TestClient(app)


def test_health_check_returns_200():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_valid_prediction(monkeypatch):
    monkeypatch.setattr(predictor, "predict", lambda temperatures: 25.678)
    response = client.post(
        "/predict",
        json={"temperatures": [20, 21, 22, 23, 24, 25, 26]},
    )
    assert response.status_code == 200
    assert response.json()["predicted_temperature"] == 25.68
    assert response.json()["unit"] == "celsius"


def test_too_few_temperatures_returns_422():
    response = client.post("/predict", json={"temperatures": [20, 21, 22]})
    assert response.status_code == 422


def test_too_many_temperatures_returns_422():
    response = client.post(
        "/predict", json={"temperatures": [20, 21, 22, 23, 24, 25, 26, 27]}
    )
    assert response.status_code == 422


def test_temperature_out_of_range_returns_422():
    response = client.post(
        "/predict", json={"temperatures": [20, 21, 22, 23, 24, 25, 100]}
    )
    assert response.status_code == 422


def test_missing_temperatures_returns_422():
    response = client.post("/predict", json={})
    assert response.status_code == 422


def test_model_unavailable_returns_503(monkeypatch):
    def unavailable(_):
        raise FileNotFoundError("Model artifacts are missing.")

    monkeypatch.setattr(predictor, "predict", unavailable)
    response = client.post(
        "/predict", json={"temperatures": [20, 21, 22, 23, 24, 25, 26]}
    )
    assert response.status_code == 503
