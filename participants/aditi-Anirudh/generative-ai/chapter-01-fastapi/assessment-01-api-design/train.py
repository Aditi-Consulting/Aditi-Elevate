
from pathlib import Path

import numpy as np
import torch
import joblib

from preprocessing import (
    load_data,
    extract_target,
    normalise_data,
    create_sequences
)

from model import EnergyRNN

from training import (
    create_dataloader,
    train_model
)

from evaluation import (
    predict,
    inverse_transform_predictions,
    calculate_metrics,
    plot_predictions
)


DATA_PATH = "data/energydata_complete.csv"
ARTIFACT_DIR = Path("artifacts")

SEQUENCE_LENGTH = 60
BATCH_SIZE = 32
EPOCHS = 30
LEARNING_RATE = 0.001


def main():

    ARTIFACT_DIR.mkdir(exist_ok=True)

    # 1. Load data
    df = load_data(DATA_PATH)
    values = extract_target(df)

    # 2. Chronological 70/15/15 split
    train_end = int(len(values) * 0.70)
    val_end = int(len(values) * 0.85)

    train_data = values[:train_end]
    val_data = values[train_end:val_end]
    test_data = values[val_end:]

    # 3. Fit scaler on training data only
    train_scaled, val_scaled, scaler = normalise_data(
        train_data,
        val_data
    )

    test_scaled = scaler.transform(test_data)

    # 4. Create training sequences
    X_train, y_train = create_sequences(
        train_scaled,
        SEQUENCE_LENGTH
    )

    # 5. Create validation sequences with training context
    val_input = np.concatenate(
        [train_scaled[-SEQUENCE_LENGTH:], val_scaled],
        axis=0
    )

    X_val, y_val = create_sequences(
        val_input,
        SEQUENCE_LENGTH
    )

    # 6. Create test sequences with validation context
    test_input = np.concatenate(
        [val_input[-SEQUENCE_LENGTH:], test_scaled],
        axis=0
    )

    X_test, y_test = create_sequences(
        test_input,
        SEQUENCE_LENGTH
    )

    print("Train:", X_train.shape)
    print("Validation:", X_val.shape)
    print("Test:", X_test.shape)

    # 7. Create DataLoaders
    train_loader = create_dataloader(
        X_train, y_train, BATCH_SIZE, shuffle=True
    )

    val_loader = create_dataloader(
        X_val, y_val, BATCH_SIZE
    )

    test_loader = create_dataloader(
        X_test, y_test, BATCH_SIZE
    )

    # 8. Initialise model
    device = "cuda" if torch.cuda.is_available() else "cpu"

    model = EnergyRNN()

    # 9. Train using validation data
    model, history = train_model(
        model,
        train_loader,
        val_loader,
        epochs=EPOCHS,
        learning_rate=LEARNING_RATE,
        device=device
    )

    # 10. Final evaluation on unseen test data
    predictions = predict(
        model,
        test_loader,
        device
    )

    actual = y_test.numpy()

    predictions = inverse_transform_predictions(
        predictions,
        scaler
    )

    actual = inverse_transform_predictions(
        actual,
        scaler
    )

    metrics = calculate_metrics(actual, predictions)

    print("\nFinal Test Results")

    for name, value in metrics.items():
        print(f"{name}: {value:.4f}")

    # 11. Save model and scaler
    torch.save(
        model.state_dict(),
        ARTIFACT_DIR / "model.pth"
    )

    joblib.dump(
        scaler,
        ARTIFACT_DIR / "scaler.pkl"
    )

    # 12. Plot results
    plot_predictions(actual, predictions)

    print("\nTraining and evaluation completed!")


if __name__ == "__main__":
    main()
