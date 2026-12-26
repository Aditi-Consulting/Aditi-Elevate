
import numpy as np
import pandas as pd
import torch
import pytest

from preprocessing import (
    load_data,
    extract_target,
    split_data,
    normalise_data,
    create_sequences
)


def test_load_data(tmp_path):
    # Arrange
    data = pd.DataFrame({
        "date": ["2016-01-02", "2016-01-01"],
        "Appliances": [100, 50]
    })

    file_path = tmp_path / "test.csv"
    data.to_csv(file_path, index=False)

    # Act
    result = load_data(file_path)

    # Assert
    assert len(result) == 2
    assert result["date"].is_monotonic_increasing


def test_extract_target():
    # Arrange
    df = pd.DataFrame({
        "Appliances": [50, 100, 150]
    })

    # Act
    result = extract_target(df)

    # Assert
    assert result.shape == (3, 1)
    np.testing.assert_array_equal(
        result.flatten(),
        [50, 100, 150]
    )


def test_split_data():
    # Arrange
    values = np.arange(100).reshape(-1, 1)

    # Act
    train, test = split_data(values, train_ratio=0.8)

    # Assert
    assert len(train) == 80
    assert len(test) == 20
    assert train[-1][0] == 79
    assert test[0][0] == 80


def test_normalise_data():
    # Arrange
    train = np.array([[10], [20], [30]])
    test = np.array([[40], [50]])

    # Act
    train_scaled, test_scaled, scaler = normalise_data(
        train, test
    )

    # Assert
    assert train_scaled.min() == 0.0
    assert train_scaled.max() == 1.0

    # Test values can exceed 1 because scaler
    # was fitted only on training data.
    assert test_scaled.min() > 1.0


def test_create_sequences():
    # Arrange
    data = np.arange(10).reshape(-1, 1)

    # Act
    X, y = create_sequences(data, sequence_length=3)

    # Assert
    assert isinstance(X, torch.Tensor)
    assert isinstance(y, torch.Tensor)

    assert X.shape == (7, 3, 1)
    assert y.shape == (7, 1)

    # First input: [0, 1, 2]
    assert torch.equal(
        X[0],
        torch.tensor([[0.], [1.], [2.]])
    )

    # First expected output: 3
    assert y[0].item() == 3
