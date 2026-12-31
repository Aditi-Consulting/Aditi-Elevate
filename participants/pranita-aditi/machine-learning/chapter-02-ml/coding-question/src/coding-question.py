from pathlib import Path

import pandas as pd

# Locate sales.csv relative to this script so it runs from any directory
csv_path = Path(__file__).resolve().parent / "sales.csv"

# Show all columns instead of truncating with "..."
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

try:
    # Load the CSV file
    df = pd.read_csv(csv_path)

    # Display the first five rows
    print("First five rows:")
    print(df.head())

    # Show the number of missing values in each column
    print("\nMissing values in each column:")
    print(df.isnull().sum())
except FileNotFoundError:
    print("File not found")
