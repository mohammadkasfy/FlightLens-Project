import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CLEANED_DIR = BASE_DIR / "data" / "cleaned"

df = pd.read_parquet(
    CLEANED_DIR / "flights_final.parquet",
    columns=[
        "month",
        "airline",
        "arrival_delay",
        "cancelled",
        "distance"
    ],
    filters=[("month", "==", 2)],
    engine="pyarrow"
)

summary = df.groupby("airline").agg(
    total_flights=("airline", "size"),
    average_delay=("arrival_delay", "mean"),
    median_delay=("arrival_delay", "median"),
    cancelled_flights=("cancelled", "sum"),
    average_distance=("distance", "mean")
)

summary["cancellation_rate"] = (
    summary["cancelled_flights"]
    / summary["total_flights"] * 100
)

summary = summary.round(2)

summary = summary.sort_values(
    "cancellation_rate",
    ascending=False
)

print("PARQUET SELECTIVE READING")
print("Records loaded:", len(df))
print("Columns loaded:", len(df.columns))

print("\nFEBRUARY 2015 AIRLINE SUMMARY")
print(summary.to_string())