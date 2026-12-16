import argparse
from pathlib import Path

import pandas as pd
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler


def load_and_prepare_data(csv_path: str, target_column: str):
    """Load and prepare a CSV dataset for RNN training."""
    dataset = pd.read_csv(csv_path)

    if target_column not in dataset.columns:
        raise ValueError(f"Target column '{target_column}' was not found in the CSV.")

    dataset = dataset.dropna(subset=[target_column]).copy()
    features = dataset.drop(columns=[target_column])
    target = dataset[target_column]

    features = pd.get_dummies(features, dummy_na=False)
    features = features.fillna(features.median(numeric_only=True))

    if features.shape[1] == 0:
        raise ValueError("The dataset must contain at least one feature column.")

    train_features, test_features, train_target, test_target = train_test_split(
        features,
        target,
        test_size=0.2,
        random_state=42,
        stratify=target,
    )

    label_encoder = LabelEncoder()
    train_target = label_encoder.fit_transform(train_target)
    test_target = label_encoder.transform(test_target)

    scaler = StandardScaler()
    train_features = scaler.fit_transform(train_features)
    test_features = scaler.transform(test_features)

    return (
        train_features,
        test_features,
        train_target,
        test_target,
        len(label_encoder.classes_),
    )


def build_model(input_size: int, class_count: int):
    """Build a recurrent neural network for CSV classification."""
    model = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(input_size, 1)),
        tf.keras.layers.SimpleRNN(32, activation="tanh"),
        tf.keras.layers.Dropout(0.2),
        tf.keras.layers.Dense(16, activation="relu"),
    ])

    if class_count == 2:
        model.add(tf.keras.layers.Dense(1, activation="sigmoid"))
        loss = "binary_crossentropy"
    else:
        model.add(tf.keras.layers.Dense(class_count, activation="softmax"))
        loss = "sparse_categorical_crossentropy"

    model.compile(
        optimizer="adam",
        loss=loss,
        metrics=["accuracy"],
    )
    return model


def train_model(
    csv_path: str,
    target_column: str,
    epochs: int,
    batch_size: int,
    model_output: str | None,
) -> None:
    train_features, test_features, train_target, test_target, class_count = (
        load_and_prepare_data(csv_path, target_column)
    )

    # Treat each scaled feature as one recurrent timestep.
    train_sequences = train_features[..., None]
    test_sequences = test_features[..., None]

    model = build_model(train_features.shape[1], class_count)
    model.fit(
        train_sequences,
        train_target,
        epochs=epochs,
        batch_size=batch_size,
        validation_split=0.2,
        verbose=1,
    )

    loss, accuracy = model.evaluate(test_sequences, test_target, verbose=0)
    print(f"\nTest loss: {loss:.4f}")
    print(f"Test accuracy: {accuracy:.4f}")

    if model_output:
        output_path = Path(model_output).expanduser()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        model.save(output_path)
        print(f"Saved model to: {output_path}")


def parse_args() -> argparse.Namespace:
    project_directory = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Train an RNN classification model using a CSV dataset."
    )
    parser.add_argument(
        "--csv",
        default=str(project_directory / "datasets" / "sales.csv"),
        help="Path to the input CSV file.",
    )
    parser.add_argument(
        "--target",
        default="return_status",
        help="Name of the target column.",
    )
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--model-output", default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    train_model(
        csv_path=args.csv,
        target_column=args.target,
        epochs=args.epochs,
        batch_size=args.batch_size,
        model_output=args.model_output,
    )


if __name__ == "__main__":
    main()
