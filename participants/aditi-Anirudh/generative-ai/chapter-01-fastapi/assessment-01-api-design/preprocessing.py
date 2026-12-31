
import pandas as pd
import numpy as np

from sklearn.preprocessing import MinMaxScaler
import torch


def load_data(file_path):
    """Load dataset and sort by date."""

    df = pd.read_csv(file_path)

    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")

    return df


def extract_target(df, target_column="Appliances"):
    """Extract the target time series."""

    return df[target_column].values.reshape(-1, 1)


def split_data(values, train_ratio=0.8):
    """Split time series chronologically."""

    split_index = int(len(values) * train_ratio)

    train_data = values[:split_index]
    test_data = values[split_index:]

    return train_data, test_data


def normalise_data(train_data, test_data):
    """Fit scaler on training data only."""

    scaler = MinMaxScaler()

    train_scaled = scaler.fit_transform(train_data)
    test_scaled = scaler.transform(test_data)

    return train_scaled, test_scaled, scaler


def create_sequences(data, sequence_length=60):
    """Create sliding-window sequences for RNN."""

    X = []
    y = []

    for i in range(len(data) - sequence_length):

        X.append(data[i:i + sequence_length])

        y.append(data[i + sequence_length])

    X = np.array(X)
    y = np.array(y)

    return (
        torch.tensor(X, dtype=torch.float32),
        torch.tensor(y, dtype=torch.float32)
    )
