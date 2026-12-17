"""
Unit tests for the utility functions in src/churn_utils.py.

Each test builds a tiny, hand-made DataFrame so the expected result is
obvious and the tests run in milliseconds (no dependency on the real CSV).

Run from the assessment folder:
    python -m pytest tests -v
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Make the src/ folder importable without installing it as a package
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from churn_utils import (  # noqa: E402
    clean_data,
    data_quality_report,
    evaluate_model,
    handle_missing_values,
    load_data,
    select_best_model,
    split_features_target,
    split_train_test,
)


# ---------------------------------------------------------------------------
# Shared sample data
# ---------------------------------------------------------------------------
@pytest.fixture
def raw_df():
    """A small DataFrame that mimics the real dataset, including its quirks."""
    return pd.DataFrame(
        {
            "customerID": ["A1", "A2", "A3", "A4"],
            "gender": ["Male", "Female", None, "Female"],
            "tenure": [0, 10, 20, 5],
            "MonthlyCharges": [50.0, 70.0, 90.0, 60.0],
            "TotalCharges": [" ", "700", "1800", "300"],   # " " = new customer
            "Churn": ["Yes", "No", "No", "Yes"],
        }
    )


# ---------------------------------------------------------------------------
# load_data
# ---------------------------------------------------------------------------
def test_load_data_reads_csv(tmp_path, raw_df):
    csv_file = tmp_path / "data.csv"
    raw_df.to_csv(csv_file, index=False)

    df = load_data(csv_file)

    assert df.shape == raw_df.shape
    assert list(df.columns) == list(raw_df.columns)


def test_load_data_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_data(tmp_path / "does_not_exist.csv")


# ---------------------------------------------------------------------------
# data_quality_report
# ---------------------------------------------------------------------------
def test_data_quality_report_detects_blanks_and_duplicates(raw_df):
    df = pd.concat([raw_df, raw_df.iloc[[1]]])     # add one duplicate row

    report = data_quality_report(df)

    assert report["n_rows"] == 5
    # The blank " " in TotalCharges must be counted as missing
    assert report["missing_values"]["TotalCharges"] == 1
    assert report["missing_values"]["gender"] == 1
    assert report["duplicate_rows"] == 1
    assert report["duplicate_ids"] == 1


# ---------------------------------------------------------------------------
# clean_data
# ---------------------------------------------------------------------------
def test_clean_data_converts_types_and_drops_id(raw_df):
    df = clean_data(raw_df)

    assert "customerID" not in df.columns
    assert pd.api.types.is_numeric_dtype(df["TotalCharges"])
    assert np.isnan(df.loc[0, "TotalCharges"])      # " " became NaN
    # Original DataFrame must be left untouched
    assert "customerID" in raw_df.columns


# ---------------------------------------------------------------------------
# handle_missing_values
# ---------------------------------------------------------------------------
def test_handle_missing_values_fills_everything(raw_df):
    df = handle_missing_values(clean_data(raw_df))

    assert df.isna().sum().sum() == 0
    # tenure == 0 -> TotalCharges must be 0 (domain rule), not the median
    assert df.loc[0, "TotalCharges"] == 0.0
    # Missing categorical value -> most frequent value ("Female")
    assert df.loc[2, "gender"] == "Female"


def test_handle_missing_values_uses_median_for_numeric():
    df = pd.DataFrame({"tenure": [1, 2, 3], "MonthlyCharges": [10.0, np.nan, 30.0]})

    result = handle_missing_values(df)

    assert result.loc[1, "MonthlyCharges"] == 20.0


# ---------------------------------------------------------------------------
# split_features_target / split_train_test
# ---------------------------------------------------------------------------
def test_split_features_target_encodes_target(raw_df):
    X, y = split_features_target(raw_df)

    assert "Churn" not in X.columns
    assert y.tolist() == [1, 0, 0, 1]


def test_split_features_target_missing_target_raises(raw_df):
    with pytest.raises(KeyError):
        split_features_target(raw_df.drop(columns=["Churn"]))


def test_split_train_test_sizes_and_stratification():
    X = pd.DataFrame({"x": range(100)})
    y = pd.Series([1] * 20 + [0] * 80)

    X_train, X_test, y_train, y_test = split_train_test(X, y, test_size=0.25)

    assert len(X_train) == 75 and len(X_test) == 25
    # Stratified: churn rate (20%) is preserved in both sets
    assert y_train.mean() == pytest.approx(0.2)
    assert y_test.mean() == pytest.approx(0.2)


# ---------------------------------------------------------------------------
# evaluate_model / select_best_model
# ---------------------------------------------------------------------------
def test_evaluate_model_computes_expected_metrics():
    y_true = [1, 0, 1, 0]
    y_pred = [1, 0, 0, 0]          # 1 TP, 2 TN, 1 FN, 0 FP
    y_proba = [0.9, 0.1, 0.4, 0.2]

    metrics = evaluate_model(y_true, y_pred, y_proba)

    assert metrics["accuracy"] == 0.75
    assert metrics["precision"] == 1.0
    assert metrics["recall"] == 0.5
    assert metrics["f1"] == pytest.approx(0.6667, abs=1e-4)
    assert metrics["roc_auc"] == 1.0   # probabilities rank perfectly


def test_select_best_model_picks_highest_metric():
    results = {
        "Model A": {"f1": 0.55, "accuracy": 0.90},
        "Model B": {"f1": 0.62, "accuracy": 0.80},
    }

    assert select_best_model(results, metric="f1") == "Model B"
    assert select_best_model(results, metric="accuracy") == "Model A"


def test_select_best_model_empty_raises():
    with pytest.raises(ValueError):
        select_best_model({})
