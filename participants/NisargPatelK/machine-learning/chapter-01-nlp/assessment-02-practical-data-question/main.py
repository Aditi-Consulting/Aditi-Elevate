import pandas as pd

df = pd.read_csv("./sales.csv")

print(df.head())
print(df.isna().sum()) 