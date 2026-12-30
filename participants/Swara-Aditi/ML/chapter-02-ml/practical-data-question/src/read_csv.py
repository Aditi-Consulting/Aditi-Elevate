from pathlib import Path

import pandas as pd

DATASET_PATH = Path(__file__).resolve().parent / "sales.csv"

df = pd.read_csv(DATASET_PATH)
print(df.head())
print(df.isna().sum())
