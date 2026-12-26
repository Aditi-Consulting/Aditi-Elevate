import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("data/energydata_complete.csv")

# Convert date into datetime
df["date"] = pd.to_datetime(df["date"])

# Sort chronologically
df = df.sort_values("date")

# Plot energy consumption
plt.figure(figsize=(14, 5))

plt.plot(
    df["date"],
    df["Appliances"],
    linewidth=0.7
)

plt.title("Energy Consumption Over Time")
plt.xlabel("Date")
plt.ylabel("Energy Consumption (Wh)")
plt.grid(True)

plt.tight_layout()
plt.show()

# Check time intervals
print("Time intervals:")
print(df["date"].diff().value_counts().head())
# Visualise first 3 days
start_date = df["date"].min()
end_date = start_date + pd.Timedelta(days=3)

subset = df[
    (df["date"] >= start_date) &
    (df["date"] < end_date)
]

plt.figure(figsize=(14, 5))

plt.plot(
    subset["date"],
    subset["Appliances"]
)

plt.title("Energy Consumption - First 3 Days")
plt.xlabel("Date")
plt.ylabel("Consumption (Wh)")
plt.xticks(rotation=45)
plt.grid(True)

plt.tight_layout()
plt.show()