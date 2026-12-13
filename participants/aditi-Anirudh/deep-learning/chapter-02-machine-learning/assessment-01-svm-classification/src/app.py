from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC


TARGET_COLUMN = "return_status"
IDENTIFIER_COLUMNS = ["order_id", "order_line_id", "customer_id"]


def load_and_clean_data(dataset_path: Path) -> pd.DataFrame:
    dataset = pd.read_csv(dataset_path)
    if TARGET_COLUMN not in dataset.columns:
        raise ValueError(f"Target column '{TARGET_COLUMN}' was not found.")

    original_rows = len(dataset)
    duplicate_count = dataset.duplicated().sum()
    missing_target_count = dataset[TARGET_COLUMN].isna().sum()
    dataset = dataset.drop_duplicates().copy()
    dataset = dataset.dropna(subset=[TARGET_COLUMN]).copy()

    invalid_rules = {
        "quantity": lambda values: values <= 0,
        "unit_price": lambda values: values < 0,
        "discount_pct": lambda values: (values < 0) | (values > 1),
        "unit_cost": lambda values: values < 0,
    }
    invalid_value_count = 0
    for column, invalid_rule in invalid_rules.items():
        if column in dataset.columns:
            invalid_mask = invalid_rule(dataset[column])
            invalid_value_count += int(invalid_mask.fillna(False).sum())
            dataset.loc[invalid_mask, column] = pd.NA

    print("=== Data Cleaning ===")
    print(f"Original rows: {original_rows}")
    print(f"Rows after cleaning: {len(dataset)}")
    print(f"Duplicate rows removed: {duplicate_count}")
    print(f"Rows with missing target removed: {missing_target_count}")
    print(f"Invalid numeric values converted to missing: {invalid_value_count}")
    print("\nMissing values:")
    print(dataset.isna().sum().to_string())
    return dataset


def run_eda(dataset: pd.DataFrame) -> None:
    print("\n=== Exploratory Data Analysis ===")
    print("Dataset shape:", dataset.shape)
    print("\nFirst five rows:")
    print(dataset.head().to_string())
    print("\nTarget distribution:")
    print(dataset[TARGET_COLUMN].value_counts().to_string())
    print("\nNumerical feature summary:")
    print(dataset.select_dtypes(include="number").describe().T.to_string())


def prepare_features(dataset: pd.DataFrame):
    features = dataset.drop(columns=[TARGET_COLUMN])
    features = features.drop(
        columns=[column for column in IDENTIFIER_COLUMNS if column in features.columns]
    )
    target = dataset[TARGET_COLUMN]

    numerical_columns = features.select_dtypes(include="number").columns.tolist()
    categorical_columns = features.select_dtypes(exclude="number").columns.tolist()

    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])
    preprocessor = ColumnTransformer([
        ("numerical", numerical_pipeline, numerical_columns),
        ("categorical", categorical_pipeline, categorical_columns),
    ])
    return features, target, preprocessor


def evaluate_model(
    name: str,
    model,
    train_features,
    test_features,
    train_target,
    test_target,
) -> dict:
    model.fit(train_features, train_target)
    predictions = model.predict(test_features)

    metrics = {
        "Model": name,
        "Accuracy": accuracy_score(test_target, predictions),
        "Precision": precision_score(
            test_target, predictions, average="weighted", zero_division=0
        ),
        "Recall": recall_score(
            test_target, predictions, average="weighted", zero_division=0
        ),
        "F1": f1_score(
            test_target, predictions, average="weighted", zero_division=0
        ),
    }

    print(f"\n=== {name} ===")
    cross_validation_f1 = cross_val_score(
        model,
        train_features,
        train_target,
        cv=5,
        scoring="f1_weighted",
    ).mean()
    print("Cross-validation F1:", f"{cross_validation_f1:.4f}")
    print("Confusion matrix:")
    print(confusion_matrix(test_target, predictions))
    print("\nClassification report:")
    print(classification_report(test_target, predictions, zero_division=0))
    return metrics


def main() -> None:
    project_directory = Path(__file__).resolve().parent.parent
    dataset_path = project_directory / "datasets" / "sales.csv"
    dataset = load_and_clean_data(dataset_path)
    run_eda(dataset)

    features, target, preprocessor = prepare_features(dataset)
    train_features, test_features, train_target, test_target = train_test_split(
        features,
        target,
        test_size=0.20,
        random_state=42,
        stratify=target,
    )

    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42,
        ),
        "SVM": SVC(
            kernel="rbf",
            C=1.0,
            gamma="scale",
            class_weight="balanced",
            random_state=42,
        ),
    }

    results = []
    for name, classifier in models.items():
        model = Pipeline([
            ("preprocessor", preprocessor),
            ("classifier", classifier),
        ])
        results.append(
            evaluate_model(
                name,
                model,
                train_features,
                test_features,
                train_target,
                test_target,
            )
        )

    print("\n=== Model Comparison ===")
    results_table = pd.DataFrame(results).set_index("Model")
    print(results_table.to_string(float_format=lambda value: f"{value:.4f}"))

    best_model = max(results, key=lambda result: result["F1"])
    print(
        f"\nRecommendation: {best_model['Model']} "
        f"(weighted F1 = {best_model['F1']:.4f})."
    )


if __name__ == "__main__":
    main()
