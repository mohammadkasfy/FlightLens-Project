import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data/raw"
CLEANED_DIR = BASE_DIR / "data/cleaned"

df = pd.read_parquet(
    CLEANED_DIR / "flights_stage2_times.parquet"
)

airports = pd.read_csv(RAW_DIR / "airports.csv")
airlines = pd.read_csv(RAW_DIR / "airlines.csv")

# Standardize reference column names
airports.columns = airports.columns.str.strip().str.lower()
airlines.columns = airlines.columns.str.strip().str.lower()

# Flag missing airport coordinates
airports["coordinates_missing"] = (
    airports["latitude"].isna()
    | airports["longitude"].isna()
)

# Check airport reference coverage
unknown_origins = df.loc[
    ~df["origin_airport"].isin(airports["iata_code"]),
    "origin_airport"
].unique()

unknown_destinations = df.loc[
    ~df["destination_airport"].isin(airports["iata_code"]),
    "destination_airport"
].unique()

# Check airline reference coverage
unknown_airlines = df.loc[
    ~df["airline"].isin(airlines["iata_code"]),
    "airline"
].unique()

print("\nFINAL VALIDATION")
print("Total flights:", len(df))
print("Total columns:", len(df.columns))
print("Duplicate flights:", df.duplicated().sum())
print("Invalid dates:", df["flight_date"].isna().sum())
print("Missing scheduled durations:",
      df["scheduled_time"].isna().sum())

print("Unknown origin airports:", unknown_origins)
print("Unknown destination airports:", unknown_destinations)
print("Unknown airlines:", unknown_airlines)

print("Airports with missing coordinates:",
      airports["coordinates_missing"].sum())

# Save final datasets
df.to_parquet(
    CLEANED_DIR / "flights_final.parquet",
    index=False,
    compression="snappy"
)

airports.to_parquet(
    CLEANED_DIR / "airports_final.parquet",
    index=False
)

airlines.to_parquet(
    CLEANED_DIR / "airlines_final.parquet",
    index=False
)

print("\nFinal datasets saved successfully!")