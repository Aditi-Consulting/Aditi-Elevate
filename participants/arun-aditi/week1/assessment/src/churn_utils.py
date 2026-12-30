"""
churn_utils.py
--------------
Reusable helper functions for the Customer Churn prediction prototype.

Each function does exactly one job (load, check, clean, split, evaluate...)
so that it can be unit-tested in isolation (see tests/test_churn_utils.py)
and reused by the training script (src/train.py).
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# ---------------------------------------------------------------------------
# Constants describing the dataset
# ---------------------------------------------------------------------------
TARGET_COLUMN = "Churn"        # what we want to predict (Yes / No)
ID_COLUMN = "customerID"       # unique identifier -> no predictive value, dropped


# ---------------------------------------------------------------------------
# 1. Loading
# ---------------------------------------------------------------------------
def load_data(csv_path):
    """
    Load the churn dataset from a CSV file into a pandas DataFrame.

    Raises a clear error if the file is missing or empty, instead of letting
    pandas fail with a less obvious message later on.
    """
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path}")

    df = pd.read_csv(path)
    if df.empty:
        raise ValueError(f"Data file is empty: {path}")
    return df


# ---------------------------------------------------------------------------
# 2. Data-quality checks
# ---------------------------------------------------------------------------
def data_quality_report(df):
    """
    Run basic data-quality checks and return the results as a dictionary.

    Checks performed:
      * number of rows / columns
      * missing values per column (true NaN *and* blank strings like " ")
      * number of fully duplicated rows
      * number of duplicated customer IDs
      * class balance of the target column
    """
    # Blank / whitespace-only strings are a hidden form of "missing".
    # In this dataset, TotalCharges contains " " for brand-new customers.
    blank_as_nan = df.replace(r"^\s*$", np.nan, regex=True)
    missing = blank_as_nan.isna().sum()

    report = {
        "n_rows": int(df.shape[0]),
        "n_columns": int(df.shape[1]),
        "missing_values": {col: int(n) for col, n in missing.items() if n > 0},
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_ids": int(df[ID_COLUMN].duplicated().sum()) if ID_COLUMN in df else 0,
        "target_distribution": (
            df[TARGET_COLUMN].value_counts(normalize=True).round(4).to_dict()
            if TARGET_COLUMN in df
            else {}
        ),
    }
    return report


# ---------------------------------------------------------------------------
# 3. Cleaning & missing-value handling
# ---------------------------------------------------------------------------
def clean_data(df):
    """
    Fix data types and remove columns/rows that should not be used.

      * Drop exact duplicate rows.
      * Drop the customerID column (an identifier, not a feature).
      * Convert TotalCharges from text to a number. Blank values become NaN
        so they can be handled by `handle_missing_values`.
    """
    df = df.copy()                      # never modify the caller's DataFrame
    df = df.drop_duplicates()

    if ID_COLUMN in df.columns:
        df = df.drop(columns=[ID_COLUMN])

    if "TotalCharges" in df.columns:
        # errors="coerce" turns anything non-numeric (e.g. " ") into NaN
        df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")

    return df


def handle_missing_values(df):
    """
    Fill missing values so that every row can be used for training.

    Strategy:
      1. Domain rule: a customer with tenure == 0 has not been billed yet,
         so a missing TotalCharges is really 0.
      2. Any other missing numeric value -> column median (robust to outliers).
      3. Any missing categorical value   -> column mode (most frequent value).
    """
    df = df.copy()

    # 1. Domain-specific rule for brand-new customers
    if {"TotalCharges", "tenure"}.issubset(df.columns):
        new_customer = (df["tenure"] == 0) & df["TotalCharges"].isna()
        df.loc[new_customer, "TotalCharges"] = 0.0

    # 2 & 3. Generic fallback for anything still missing
    for col in df.columns:
        if df[col].isna().any():
            if pd.api.types.is_numeric_dtype(df[col]):
                df[col] = df[col].fillna(df[col].median())
            else:
                df[col] = df[col].fillna(df[col].mode().iloc[0])

    return df


# ---------------------------------------------------------------------------
# 4. Features / target separation and train-test split
# ---------------------------------------------------------------------------
def split_features_target(df, target=TARGET_COLUMN):
    """
    Separate the DataFrame into features (X) and target (y).

    The target "Yes"/"No" is encoded as 1/0 because scikit-learn metrics
    such as precision/recall treat 1 as the positive (churn) class.
    """
    if target not in df.columns:
        raise KeyError(f"Target column '{target}' not found in data")

    X = df.drop(columns=[target])
    y = df[target].map({"Yes": 1, "No": 0})

    if y.isna().any():
        raise ValueError(f"Target column '{target}' must only contain 'Yes'/'No'")
    return X, y.astype(int)


def split_train_test(X, y, test_size=0.2, random_state=42):
    """
    Split features and target into training and testing sets.

    `stratify=y` keeps the churn ratio (~26%) the same in both sets, which
    is important for an imbalanced problem like churn.
    """
    return train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )


# ---------------------------------------------------------------------------
# 5. Preprocessing pipeline
# ---------------------------------------------------------------------------
def build_preprocessor(X):
    """
    Build a ColumnTransformer that prepares raw features for the models:

      * numeric columns     -> median imputation + standard scaling
      * categorical columns -> mode imputation + one-hot encoding

    The imputers are a safety net for unseen missing values at prediction
    time. Because this lives inside a Pipeline it is fitted on the training
    data only, which avoids data leakage from the test set.
    """
    numeric_cols = X.select_dtypes(include="number").columns.tolist()
    categorical_cols = X.select_dtypes(exclude="number").columns.tolist()

    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            # handle_unknown="ignore" -> a new category at prediction time
            # becomes all zeros instead of crashing the model
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, numeric_cols),
            ("cat", categorical_pipeline, categorical_cols),
        ]
    )


# ---------------------------------------------------------------------------
# 6. Evaluation
# ---------------------------------------------------------------------------
def evaluate_model(y_true, y_pred, y_proba=None):
    """
    Compute classification metrics for one model.

      * accuracy  - overall share of correct predictions (can be misleading
                    on imbalanced data, so it is not used alone)
      * precision - of customers flagged as churners, how many really churn
      * recall    - of real churners, how many we managed to catch
      * f1        - harmonic mean of precision and recall
      * roc_auc   - how well the model ranks churners above non-churners
                    (needs predicted probabilities)
    """
    metrics = {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
    }
    if y_proba is not None:
        metrics["roc_auc"] = roc_auc_score(y_true, y_proba)

    return {name: round(float(value), 4) for name, value in metrics.items()}


def select_best_model(results, metric="f1"):
    """
    Pick the model with the highest value of `metric`.

    `results` is a dict like {"Logistic Regression": {"f1": 0.6, ...}, ...}.
    Returns the name of the best model.
    """
    if not results:
        raise ValueError("No model results to compare")
    return max(results, key=lambda name: results[name][metric])
