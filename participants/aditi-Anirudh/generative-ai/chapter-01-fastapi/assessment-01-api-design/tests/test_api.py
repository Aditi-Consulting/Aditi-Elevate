
from fastapi.testclient import TestClient

from main import app


def test_health():

    with TestClient(app) as client:

        response = client.get("/health")

        assert response.status_code == 200

        assert response.json()["model_loaded"] is True


def test_prediction():

    with TestClient(app) as client:

        payload = {
            "history": [60.0] * 60
        }

        response = client.post(
            "/predict",
            json=payload
        )

        assert response.status_code == 200

        result = response.json()

        assert "predicted_consumption" in result
        assert result["unit"] == "Wh"


def test_invalid_sequence_length():

    with TestClient(app) as client:

        payload = {
            "history": [60.0] * 10
        }

        response = client.post(
            "/predict",
            json=payload
        )

        assert response.status_code == 400
