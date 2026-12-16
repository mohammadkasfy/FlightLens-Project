
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data" / "raw"
CLEANED_DIR = BASE_DIR / "data" / "cleaned"
REPORT_DIR = BASE_DIR / "report"

CLEANED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load original dataset
df = pd.read_csv(
    RAW_DIR / "flights.csv",
    low_memory=False
)

original_rows = len(df)

print("Original rows:", original_rows)

# STEP 1: Standardize column names
df.columns = df.columns.str.strip().str.lower()

print("Step 1: Column names standardized.")

# STEP 2: Check duplicate records
duplicates = df.duplicated().sum()

df = df.drop_duplicates()

print("Step 2: Duplicate rows removed:", duplicates)

# STEP 3: Construct flight date
df["flight_date"] = pd.to_datetime(
    df[["year", "month", "day"]],
    errors="coerce"
)

print("Step 3: Flight dates constructed.")
print("Invalid dates:", df["flight_date"].isna().sum())

# STEP 4: Handle missing tail numbers
missing_tail = df["tail_number"].isna().sum()

df["tail_number_missing"] = df["tail_number"].isna()

print("Step 4: Unknown tail numbers flagged:", missing_tail)

# STEP 5: Decode cancellation reasons
cancellation_mapping = {
    "A": "Airline",
    "B": "Weather",
    "C": "National Air System",
    "D": "Security"
}

df["cancellation_description"] = (
    df["cancellation_reason"].map(cancellation_mapping)
)

# Non-cancelled flights have no cancellation reason
df.loc[
    df["cancelled"].eq(0),
    "cancellation_description"
] = "Not Applicable"

print("Step 5: Cancellation reasons standardized.")

# STEP 6: Create flight status
df["flight_status"] = "Completed"

df.loc[
    df["diverted"].eq(1),
    "flight_status"
] = "Diverted"

df.loc[
    df["cancelled"].eq(1),
    "flight_status"
] = "Cancelled"

print("Step 6: Flight status created.")

# STEP 7: Classify arrival delays
df["arrival_status"] = "Unknown"

df.loc[
    df["arrival_delay"].lt(0),
    "arrival_status"
] = "Early"

df.loc[
    df["arrival_delay"].between(0, 14),
    "arrival_status"
] = "On Time"

df.loc[
    df["arrival_delay"].ge(15),
    "arrival_status"
] = "Delayed"

df.loc[
    df["cancelled"].eq(1),
    "arrival_status"
] = "Cancelled"

df.loc[
    df["diverted"].eq(1),
    "arrival_status"
] = "Diverted"

print("Step 7: Arrival status classified.")

# STEP 8: Flag missing scheduled durations
df["scheduled_time_missing"] = (
    df["scheduled_time"].isna()
)

print("Step 8: Missing scheduled durations flagged.")

# STEP 9: Flag extreme arrival delays
df["extreme_arrival_delay"] = (
    df["arrival_delay"].ge(360)
    .where(df["arrival_delay"].notna())
    .astype("boolean")
)

print("Step 9: Extreme delays flagged.")

# STEP 10: Identify inconsistent airport identifiers
df["numeric_origin_code"] = (
    df["origin_airport"].str.fullmatch(r"\d+")
)

df["numeric_destination_code"] = (
    df["destination_airport"].str.fullmatch(r"\d+")
)

print("Step 10: Inconsistent airport identifiers flagged.")

# Display results
print("\nFLIGHT STATUS:")
print(df["flight_status"].value_counts())

print("\nARRIVAL STATUS:")
print(df["arrival_status"].value_counts())

print("\nCANCELLATION DESCRIPTIONS:")
print(df["cancellation_description"].value_counts())

print("\nEXTREME ARRIVAL DELAYS:")
print(df["extreme_arrival_delay"].sum())

print("\nORIGINAL ROWS:", original_rows)
print("CURRENT ROWS:", len(df))

# Save intermediate dataset
output_path = CLEANED_DIR / "flights_stage1.parquet"

df.to_parquet(
    output_path,
    engine="pyarrow",
    compression="snappy",
    index=False
)

print("\nIntermediate dataset saved:", output_path)

print("\nCLEANING STAGE 1 COMPLETED!")

