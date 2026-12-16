import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data/raw"
CLEANED_DIR = BASE_DIR / "data/cleaned"

# Load the Stage 1 dataset
df = pd.read_parquet(
    CLEANED_DIR / "flights_stage1.parquet"
)

# Load the validated airport mapping
mapping = pd.read_csv(
    RAW_DIR / "airport_mapping.csv",
    dtype=str
)

airport_map = mapping.set_index("airport_id")["iata_code"]

# Preserve the original identifiers
df["original_origin_airport"] = df["origin_airport"]
df["original_destination_airport"] = df["destination_airport"]

# Identify numerical airport IDs
origin_mask = df["origin_airport"].str.fullmatch(r"\d+", na=False)
dest_mask = df["destination_airport"].str.fullmatch(r"\d+", na=False)

# Map numerical IDs to alphabetical codes
origin_fixed = df.loc[origin_mask, "origin_airport"].map(airport_map)
dest_fixed = df.loc[dest_mask, "destination_airport"].map(airport_map)

# Validate before replacing
if origin_fixed.isna().any() or dest_fixed.isna().any():
    raise ValueError("Unmatched airport identifiers found")

# Apply corrections
df.loc[origin_mask, "origin_airport"] = origin_fixed
df.loc[dest_mask, "destination_airport"] = dest_fixed

# Verify results
print("Origin identifiers corrected:", origin_mask.sum())
print("Destination identifiers corrected:", dest_mask.sum())

print("Remaining numerical origin IDs:",
      df["origin_airport"].str.fullmatch(r"\d+", na=False).sum())

print("Remaining numerical destination IDs:",
      df["destination_airport"].str.fullmatch(r"\d+", na=False).sum())

print("Dataset shape:", df.shape)

# Save intermediate dataset
df.to_parquet(
    CLEANED_DIR / "flights_stage2_airports.parquet",
    engine="pyarrow",
    compression="snappy",
    index=False
)

print("Airport correction completed!")