
import numpy as np
import torch
import matplotlib.pyplot as plt


def predict(model, loader, device="cpu"):

    model.eval()

    predictions = []

    with torch.no_grad():

        for X_batch, _ in loader:

            X_batch = X_batch.to(device)

            output = model(X_batch)

            predictions.append(output.cpu().numpy())

    return np.concatenate(predictions, axis=0)


def inverse_transform_predictions(values, scaler):

    return scaler.inverse_transform(values)


def calculate_metrics(actual, predicted):

    actual = np.asarray(actual).reshape(-1)
    predicted = np.asarray(predicted).reshape(-1)

    mse = np.mean((actual - predicted) ** 2)

    mae = np.mean(np.abs(actual - predicted))

    rmse = np.sqrt(mse)

    return {
        "MAE": float(mae),
        "MSE": float(mse),
        "RMSE": float(rmse)
    }


def plot_predictions(actual, predicted):

    plt.figure(figsize=(14, 5))

    plt.plot(
        actual[:300],
        label="Actual",
        linewidth=1
    )

    plt.plot(
        predicted[:300],
        label="Predicted",
        linewidth=1
    )

    plt.title("Actual vs Predicted Energy Consumption")

    plt.xlabel("Time Steps")

    plt.ylabel("Energy Consumption (Wh)")

    plt.legend()

    plt.grid(True)

    plt.tight_layout()

    plt.show()
