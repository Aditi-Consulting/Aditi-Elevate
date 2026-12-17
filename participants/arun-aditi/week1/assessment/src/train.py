"""
train.py
--------
End-to-end Customer Churn prediction prototype.

Steps:
  1. Load data from CSV
  2. Run data-quality checks
  3. Clean data and handle missing values
  4. Separate features (X) and target (y)
  5. Split into training and testing sets
  6. Train two classification models
  7. Compare them using several metrics
  8. Select and explain the best model

Run from the assessment folder:
    python src/train.py
    python src/train.py --data Customer-Churn.csv --output outputs
"""

import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.pipeline import Pipeline

from churn_utils import (
    build_preprocessor,
    clean_data,
    data_quality_report,
    evaluate_model,
    handle_missing_values,
    load_data,
    select_best_model,
    split_features_target,
    split_train_test,
)

# Folder that contains this assessment (one level above src/)
BASE_DIR = Path(__file__).resolve().parent.parent

# Metric used to choose the winning model. F1 balances precision and recall,
# which matters more than accuracy because only ~26% of customers churn.
SELECTION_METRIC = "f1"
RANDOM_STATE = 42


def parse_args():
    """Read optional command-line arguments (data path and output folder)."""
    parser = argparse.ArgumentParser(description="Train customer churn models")
    parser.add_argument(
        "--data",
        default=str(BASE_DIR / "Customer-Churn.csv"),
        help="Path to the churn CSV file",
    )
    parser.add_argument(
        "--output",
        default=str(BASE_DIR / "outputs"),
        help="Folder where metrics and the trained model are saved",
    )
    return parser.parse_args()


def get_models():
    """
    Define the candidate models.

    * Logistic Regression - simple, fast, and easy to interpret (coefficients).
    * Random Forest       - non-linear ensemble of decision trees that can
                            capture interactions between features.

    class_weight="balanced" gives more weight to the minority (churn) class,
    so the models do not simply predict "No churn" for everyone.
    """
    return {
        "Logistic Regression": LogisticRegression(
            max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=300,
            max_depth=10,          # limit depth to reduce overfitting
            min_samples_leaf=5,
            class_weight="balanced",
            random_state=RANDOM_STATE,
            n_jobs=-1,
        ),
    }


def get_feature_importance(pipeline, top_n=10):
    """
    Explain a fitted pipeline by listing its most influential features.

    * Logistic Regression -> coefficients (sign shows direction:
      positive = increases churn risk, negative = reduces it).
    * Random Forest       -> impurity-based feature importances (always >= 0).
    """
    preprocessor = pipeline.named_steps["preprocessor"]
    model = pipeline.named_steps["model"]
    feature_names = preprocessor.get_feature_names_out()

    if hasattr(model, "coef_"):
        values = model.coef_[0]
        label = "coefficient"
    else:
        values = model.feature_importances_
        label = "importance"

    importance = pd.DataFrame({"feature": feature_names, label: values})
    # Sort by absolute value so strong negative coefficients are also shown
    importance["abs"] = importance[label].abs()
    importance = importance.sort_values("abs", ascending=False).drop(columns="abs")

    # Remove the "num__" / "cat__" prefixes added by ColumnTransformer
    importance["feature"] = importance["feature"].str.replace(
        r"^(num|cat)__", "", regex=True
    )
    return importance.head(top_n).reset_index(drop=True)


def main():
    args = parse_args()
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------ 1
    print("=" * 70)
    print("1. Loading data")
    df = load_data(args.data)
    print(f"   Loaded {df.shape[0]} rows x {df.shape[1]} columns from {args.data}")

    # ------------------------------------------------------------------ 2
    print("\n2. Data-quality checks")
    report = data_quality_report(df)
    for key, value in report.items():
        print(f"   {key}: {value}")

    # ------------------------------------------------------------------ 3
    print("\n3. Cleaning data and handling missing values")
    df = clean_data(df)
    print(f"   Missing values after type conversion: {int(df.isna().sum().sum())}")
    df = handle_missing_values(df)
    print(f"   Missing values after handling:        {int(df.isna().sum().sum())}")

    # ------------------------------------------------------------------ 4
    print("\n4. Separating features and target")
    X, y = split_features_target(df)
    print(f"   Features: {X.shape[1]} columns | Target: '{y.name}' (1 = churn)")

    # ------------------------------------------------------------------ 5
    print("\n5. Splitting into train / test sets (80 / 20, stratified)")
    X_train, X_test, y_train, y_test = split_train_test(
        X, y, test_size=0.2, random_state=RANDOM_STATE
    )
    print(f"   Train: {len(X_train)} rows | Test: {len(X_test)} rows")

    # ------------------------------------------------------------------ 6 & 7
    print("\n6. Training models and 7. comparing metrics on the test set")
    results = {}
    fitted_pipelines = {}

    for name, model in get_models().items():
        # Each model gets its own preprocessing + model pipeline, so the
        # scaler/encoder are fitted on the training data only.
        pipeline = Pipeline(
            steps=[
                ("preprocessor", build_preprocessor(X_train)),
                ("model", model),
            ]
        )
        pipeline.fit(X_train, y_train)

        y_pred = pipeline.predict(X_test)
        y_proba = pipeline.predict_proba(X_test)[:, 1]   # probability of churn

        results[name] = evaluate_model(y_test, y_pred, y_proba)
        fitted_pipelines[name] = pipeline

    comparison = pd.DataFrame(results).T          # one row per model
    print()
    print(comparison.to_string())
    comparison.to_csv(output_dir / "model_comparison.csv")

    # ------------------------------------------------------------------ 8
    best_name = select_best_model(results, metric=SELECTION_METRIC)
    best_pipeline = fitted_pipelines[best_name]
    y_pred_best = best_pipeline.predict(X_test)

    print("\n" + "=" * 70)
    print(f"8. Selected model: {best_name} (highest {SELECTION_METRIC.upper()})")
    print("=" * 70)

    print("\nConfusion matrix (rows = actual, columns = predicted) [No, Yes]:")
    print(confusion_matrix(y_test, y_pred_best))

    print("\nClassification report:")
    print(classification_report(y_test, y_pred_best, target_names=["No churn", "Churn"]))

    importance = get_feature_importance(best_pipeline, top_n=10)
    print("Top 10 features driving the prediction:")
    print(importance.to_string(index=False))
    importance.to_csv(output_dir / "feature_importance.csv", index=False)

    # Save the trained model and a summary for later use / review
    joblib.dump(best_pipeline, output_dir / "best_model.joblib")
    summary = {
        "selected_model": best_name,
        "selection_metric": SELECTION_METRIC,
        "data_quality": report,
        "metrics": results,
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2))

    print(f"\nArtifacts saved to: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
