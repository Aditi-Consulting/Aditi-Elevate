
import numpy as np
import torch

from sklearn.preprocessing import MinMaxScaler

from model import EnergyRNN

from evaluation import (
    predict,
    inverse_transform_predictions,
    calculate_metrics
)

from training import create_dataloader


def test_predict():

    X = torch.randn(20, 60, 1)
    y = torch.randn(20, 1)

    loader = create_dataloader(X, y, batch_size=5)

    model = EnergyRNN()

    predictions = predict(model, loader)

    assert predictions.shape == (20, 1)


def test_inverse_transform_predictions():

    scaler = MinMaxScaler()

    scaler.fit(np.array([[0], [100]]))

    values = np.array([[0.5]])

    result = inverse_transform_predictions(values, scaler)

    assert np.isclose(result[0][0], 50)


def test_calculate_metrics():

    actual = np.array([[100], [200], [300]])

    predicted = np.array([[110], [190], [300]])

    metrics = calculate_metrics(actual, predicted)

    assert np.isclose(metrics["MAE"], 6.6666667)

    assert np.isclose(metrics["MSE"], 66.6666667)

    assert np.isclose(metrics["RMSE"], np.sqrt(66.6666667))


def test_perfect_predictions():

    actual = np.array([100, 200, 300])

    metrics = calculate_metrics(actual, actual)

    assert metrics["MAE"] == 0
    assert metrics["MSE"] == 0
    assert metrics["RMSE"] == 0
