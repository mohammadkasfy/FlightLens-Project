import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data/raw"

# Load only the required columns
bts = pd.read_csv(
    RAW_DIR / "bts_october_2015.csv",
    usecols=[
        "OriginAirportID",
        "Origin",
        "DestAirportID",
        "Dest"
    ]
)

# Extract origin airport mappings
origin = bts[["OriginAirportID", "Origin"]].rename(
    columns={
        "OriginAirportID": "airport_id",
        "Origin": "iata_code"
    }
)

# Extract destination airport mappings
destination = bts[["DestAirportID", "Dest"]].rename(
    columns={
        "DestAirportID": "airport_id",
        "Dest": "iata_code"
    }
)

# Combine both mappings
mapping = pd.concat(
    [origin, destination],
    ignore_index=True
).drop_duplicates()

# Check for conflicting airport codes
conflicts = mapping.groupby("airport_id")["iata_code"].nunique()

print("\nAIRPORT MAPPING:")
print(mapping.head(20).to_string(index=False))

print("\nTotal unique airport IDs:")
print(mapping["airport_id"].nunique())

print("\nMissing values:")
print(mapping.isna().sum())

print("\nConflicting airport IDs:")
print(conflicts[conflicts > 1])

print("\nMapping shape:")
print(mapping.shape)

# Check that the reference mapping is valid
if mapping.isna().any().any():
    raise ValueError("Missing values in airport mapping")

if (conflicts > 1).any():
    raise ValueError("Conflicting airport codes found")

# Convert airport IDs to strings
mapping["airport_id"] = mapping["airport_id"].astype(str)

# Load only the airport columns
flights = pd.read_parquet(
    BASE_DIR / "data/cleaned/flights_stage1.parquet",
    columns=["origin_airport", "destination_airport"]
)

# Collect all unique airport identifiers
codes = pd.concat([
    flights["origin_airport"],
    flights["destination_airport"]
]).drop_duplicates()

# Select numerical identifiers
numeric_codes = codes[codes.str.fullmatch(r"\d+", na=False)]

# Check which identifiers have no matching code
unmatched = numeric_codes[
    ~numeric_codes.isin(mapping["airport_id"])
]

print("\nUnique numerical airport IDs:", len(numeric_codes))
print("Unmatched airport IDs:", len(unmatched))
print(unmatched.to_string(index=False))

# Save the validated reference
if unmatched.empty:
    mapping.to_csv(
        RAW_DIR / "airport_mapping.csv",
        index=False
    )
    print("\nAirport mapping saved successfully!")