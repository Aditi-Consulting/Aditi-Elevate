import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.tree import DecisionTreeRegressor

from app.config import DATA_DIR, ARTIFACT_DIR, MODEL_PATH, METADATA_PATH, WINDOW_SIZE


DATA_PATH = DATA_DIR / "DailyDelhiClimateTrain.csv"


def load_temperature_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. Run `python download_dataset.py` "
            "or place DailyDelhiClimateTrain.csv in the data folder."
        )

    df = pd.read_csv(DATA_PATH)
    required = {"date", "meantemp"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["meantemp"] = pd.to_numeric(df["meantemp"], errors="coerce")
    df = df.dropna(subset=["date", "meantemp"]).sort_values("date")
    df = df.drop_duplicates(subset=["date"]).reset_index(drop=True)

    if len(df) < 50:
        raise ValueError("Dataset is too small. Expected at least 50 daily records.")
    return df


def make_supervised_data(df: pd.DataFrame):
    # The model uses only past temperature values to predict the next day.
    values = df["meantemp"].to_numpy(dtype=float)
    rows = []
    targets = []
    target_dates = []

    for target_index in range(WINDOW_SIZE, len(values)):
        history = values[target_index - WINDOW_SIZE:target_index]
        rows.append({
            "lag_1": history[-1],
            "lag_2": history[-2],
            "lag_3": history[-3],
            "lag_4": history[-4],
            "lag_5": history[-5],
            "lag_6": history[-6],
            "lag_7": history[-7],
            "mean_7": history.mean(),
            "std_7": history.std(ddof=0),
            "min_7": history.min(),
            "max_7": history.max(),
        })
        targets.append(values[target_index])
        target_dates.append(df.loc[target_index, "date"])

    return pd.DataFrame(rows), np.asarray(targets), pd.Series(target_dates)


def main():
    print("Loading Kaggle Delhi climate dataset...")
    df = load_temperature_data()
    X, y, dates = make_supervised_data(df)

    # Chronological split: earlier observations train; later observations validate.
    split = int(len(X) * 0.8)
    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y[:split], y[split:]

    candidates = {
        "Linear Regression": LinearRegression(),
        "Decision Tree": DecisionTreeRegressor(
            max_depth=5, min_samples_leaf=5, random_state=42
        ),
        "Random Forest": RandomForestRegressor(
            n_estimators=300,
            max_depth=8,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1,
        ),
    }

    results = []
    trained = {}
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        mae = mean_absolute_error(y_test, predictions)
        rmse = float(np.sqrt(mean_squared_error(y_test, predictions)))
        r2 = r2_score(y_test, predictions)
        results.append({"model": name, "mae": float(mae), "rmse": rmse, "r2": float(r2)})
        trained[name] = model
        print(f"{name:18s} MAE={mae:.3f}  RMSE={rmse:.3f}  R2={r2:.3f}")

    # Select the model with the lowest validation MAE.
    best_result = min(results, key=lambda item: item["mae"])
    best_name = best_result["model"]
    best_model = trained[best_name]

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_model, MODEL_PATH)
    metadata = {
        "selected_model": best_name,
        "window_size": WINDOW_SIZE,
        "features": list(X.columns),
        "validation_metrics": results,
        "training_rows": int(len(X_train)),
        "validation_rows": int(len(X_test)),
        "validation_start_date": str(dates.iloc[split].date()),
        "validation_end_date": str(dates.iloc[-1].date()),
        "target": "next_day_meantemp_celsius",
    }
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    print(f"\nSelected model: {best_name}")
    print(f"Saved model: {MODEL_PATH}")
    print(f"Saved metadata: {METADATA_PATH}")


if __name__ == "__main__":
    main()
