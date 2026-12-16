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
from sklearn.model_selection import StratifiedGroupKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import LinearSVC


TARGET_COLUMN = "Segment"
GROUP_COLUMN = "Customer ID"
REQUIRED_COLUMNS = {
    TARGET_COLUMN,
    GROUP_COLUMN,
    "Order Date",
    "Ship Date",
    "Ship Mode",
    "City",
    "State",
    "Region",
    "Category",
    "Sub-Category",
    "Sales",
    "Quantity",
    "Discount",
    "Profit",
}
IDENTIFIER_COLUMNS = {
    "Row ID",
    "Order ID",
    GROUP_COLUMN,
    "Customer Name",
    "Product ID",
    "Product Name",
    "Postal Code",
    TARGET_COLUMN,
}


def load_and_clean_data(dataset_path: Path) -> pd.DataFrame:
    try:
        dataset = pd.read_csv(dataset_path, encoding="utf-8-sig")
    except UnicodeDecodeError:
        print("CSV is not UTF-8 encoded; reading with Windows-1252.")
        dataset = pd.read_csv(dataset_path, encoding="cp1252")

    missing_columns = REQUIRED_COLUMNS.difference(dataset.columns)
    if missing_columns:
        missing_names = ", ".join(sorted(missing_columns))
        raise ValueError(f"Dataset is missing required columns: {missing_names}")

    original_rows = len(dataset)
    duplicate_count = int(dataset.duplicated().sum())
    missing_target_count = int(dataset[TARGET_COLUMN].isna().sum())
    dataset = dataset.drop_duplicates().dropna(subset=[TARGET_COLUMN]).copy()

    if dataset[TARGET_COLUMN].nunique() < 2:
        raise ValueError(f"'{TARGET_COLUMN}' must contain at least two classes.")

    print("=== Data Cleaning ===")
    print(f"Original rows: {original_rows}")
    print(f"Rows after removing duplicates/missing targets: {len(dataset)}")
    print(f"Duplicate rows removed: {duplicate_count}")
    print(f"Rows with missing target removed: {missing_target_count}")
    print("\nMissing values:")
    print(dataset.isna().sum().to_string())
    return dataset


def run_eda(dataset: pd.DataFrame) -> None:
    print("\n=== Exploratory Data Analysis ===")
    print("Dataset shape:", dataset.shape)
    print("Unique customers:", dataset[GROUP_COLUMN].nunique())
    print("\nTarget distribution:")
    print(dataset[TARGET_COLUMN].value_counts().to_string())
    print("\nNumerical feature summary:")
    print(
        dataset[["Sales", "Quantity", "Discount", "Profit"]]
        .describe()
        .T.to_string()
    )
    print("\nSales by customer segment:")
    print(dataset.groupby(TARGET_COLUMN)["Sales"].agg(["count", "mean", "median"]).to_string())


def prepare_features(dataset: pd.DataFrame):
    features = dataset.drop(
        columns=[column for column in IDENTIFIER_COLUMNS if column in dataset.columns]
    ).copy()
    target = dataset[TARGET_COLUMN].copy()
    customer_groups = dataset[GROUP_COLUMN].copy()

    order_dates = pd.to_datetime(features.pop("Order Date"), errors="coerce")
    ship_dates = pd.to_datetime(features.pop("Ship Date"), errors="coerce")
    features["Order Month"] = order_dates.dt.month
    features["Order Day Of Week"] = order_dates.dt.day_of_week
    features["Ship Days"] = (ship_dates - order_dates).dt.days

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
    return features, target, customer_groups, preprocessor


def evaluate_model(
    name: str,
    classifier,
    preprocessor: ColumnTransformer,
    train_features: pd.DataFrame,
    test_features: pd.DataFrame,
    train_target: pd.Series,
    test_target: pd.Series,
    train_groups: pd.Series,
    labels: list[str],
) -> dict:
    model = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", classifier),
    ])
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(
        model,
        train_features,
        train_target,
        groups=train_groups,
        cv=cv,
        scoring="f1_macro",
    )

    model.fit(train_features, train_target)
    predictions = model.predict(test_features)
    metrics = {
        "Model": name,
        "CV Macro F1": cv_scores.mean(),
        "Test Accuracy": accuracy_score(test_target, predictions),
        "Test Macro F1": f1_score(
            test_target, predictions, average="macro", zero_division=0
        ),
        "Test Weighted F1": f1_score(
            test_target, predictions, average="weighted", zero_division=0
        ),
        "Test Precision": precision_score(
            test_target, predictions, average="macro", zero_division=0
        ),
        "Test Recall": recall_score(
            test_target, predictions, average="macro", zero_division=0
        ),
    }

    print(f"\n=== {name} ===")
    print(f"Mean 5-fold customer-grouped CV macro F1: {cv_scores.mean():.4f}")
    print("Confusion matrix (rows=true, columns=predicted):")
    print(confusion_matrix(test_target, predictions, labels=labels))
    print("\nClassification report:")
    print(
        classification_report(
            test_target,
            predictions,
            labels=labels,
            zero_division=0,
        )
    )
    return metrics


def main() -> None:
    project_directory = Path(__file__).resolve().parent.parent
    dataset_path = project_directory / "datasets" / "sales.csv"
    dataset = load_and_clean_data(dataset_path)
    run_eda(dataset)

    features, target, customer_groups, preprocessor = prepare_features(dataset)
    labels = sorted(target.unique())
    outer_cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    train_indices, test_indices = next(
        outer_cv.split(features, target, groups=customer_groups)
    )

    train_features = features.iloc[train_indices]
    test_features = features.iloc[test_indices]
    train_target = target.iloc[train_indices]
    test_target = target.iloc[test_indices]
    train_groups = customer_groups.iloc[train_indices]
    test_groups = customer_groups.iloc[test_indices]

    if set(train_groups).intersection(test_groups):
        raise RuntimeError("Customer group leakage detected in train-test split.")

    print(
        f"\nTrain rows: {len(train_features)}; test rows: {len(test_features)}"
    )
    print(
        "Customer overlap between train/test:",
        len(set(train_groups).intersection(test_groups)),
    )

    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            random_state=42,
        ),
        "Linear SVM": LinearSVC(
            class_weight="balanced",
            max_iter=10000,
            random_state=42,
        ),
    }

    results = [
        evaluate_model(
            name,
            classifier,
            preprocessor,
            train_features,
            test_features,
            train_target,
            test_target,
            train_groups,
            labels,
        )
        for name, classifier in models.items()
    ]

    print("\n=== Model Comparison ===")
    results_table = pd.DataFrame(results).set_index("Model")
    print(results_table.to_string(float_format=lambda value: f"{value:.4f}"))

    best_model = max(results, key=lambda result: result["CV Macro F1"])
    print(
        f"\nRecommendation: {best_model['Model']} based on its highest "
        f"customer-grouped cross-validation macro F1 "
        f"({best_model['CV Macro F1']:.4f})."
    )


if __name__ == "__main__":
    main()
