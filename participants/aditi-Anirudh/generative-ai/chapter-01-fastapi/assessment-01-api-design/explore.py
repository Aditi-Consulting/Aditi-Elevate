import pandas as pd

# Load dataset
df = pd.read_csv("data/energydata_complete.csv")

# Display first five records
print(df.head())

# Dataset dimensions
print("\nDataset shape:")
print(df.shape)

# Column names
print("\nColumns:")
print(df.columns.tolist())

# Check missing values
print("\nMissing values:")
print(df.isnull().sum())

# Statistical information
print("\nStatistical summary:")
print(df.describe())