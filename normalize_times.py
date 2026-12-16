import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CLEANED_DIR = BASE_DIR / "data/cleaned"

df = pd.read_parquet(
    CLEANED_DIR / "flights_stage2_airports.parquet"
)

time_columns = [
    "scheduled_departure",
    "departure_time",
    "wheels_off",
    "wheels_on",
    "scheduled_arrival",
    "arrival_time"
]

total_rollovers = 0

for col in time_columns:

    values = df[col]

    hours = values // 100
    minutes = values % 100

    rollover = values.eq(2400)

    valid = (
        values.between(0, 2359)
        & minutes.lt(60)
        & values.mod(1).eq(0)
    ) | rollover

    invalid = values.notna() & ~valid

    normalized = (hours * 60 + minutes) % 1440

    df[col + "_minutes"] = (
        normalized.where(valid).astype("Int16")
    )

    df[col + "_rollover"] = (
        rollover.where(valid).astype("boolean")
    )

    total_rollovers += rollover.sum()

    print(f"\nColumn: {col}")
    print("Midnight rollovers:", rollover.sum())
    print("Invalid times:", invalid.sum())
    print("Missing values:", values.isna().sum())

print("\nTotal midnight rollovers:", total_rollovers)
print("Dataset shape:", df.shape)

df.to_parquet(
    CLEANED_DIR / "flights_stage2_times.parquet",
    engine="pyarrow",
    compression="snappy",
    index=False
)

print("\nTime normalization completed!")