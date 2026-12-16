import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data/raw"
CLEANED_DIR = BASE_DIR / "data/cleaned"

# Load only the necessary flight columns
df = pd.read_parquet(
    CLEANED_DIR / "flights_stage2_times.parquet",
    columns=[
        "flight_date",
        "airline",
        "flight_number",
        "origin_airport",
        "destination_airport",
        "scheduled_departure",
        "scheduled_arrival",
        "scheduled_time",
        "elapsed_time",
        "cancelled",
        "diverted"
    ]
)

print("\nMISSING SCHEDULED DURATIONS:")
print(
    df.loc[df["scheduled_time"].isna()]
    .to_string(index=False)
)

# Inspect airport coordinates
airports = pd.read_csv(RAW_DIR / "airports.csv")

missing_coordinates = (
    airports["LATITUDE"].isna()
    | airports["LONGITUDE"].isna()
)

print("\nAIRPORTS WITH MISSING COORDINATES:")
print(
    airports.loc[missing_coordinates]
    .to_string(index=False)
)