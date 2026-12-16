
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

df = pd.read_csv(
    BASE_DIR / "data/raw/flights.csv",
    low_memory=False
)

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

# 1. Cancelled and diverted flights
print("\nFLIGHT STATUS:")
print(df[["CANCELLED", "DIVERTED"]].value_counts())

# 2. Missing arrival delays by flight status
print("\nMISSING ARRIVAL DELAYS BY STATUS:")
print(
    df.assign(
        MISSING_DELAY=df["ARRIVAL_DELAY"].isna()
    )
    .groupby(["CANCELLED", "DIVERTED"])
    ["MISSING_DELAY"].sum()
)

# 3. Missing cancellation reasons
print("\nCANCELLED FLIGHTS WITHOUT A REASON:")
print(
    (
        df["CANCELLED"].eq(1)
        & df["CANCELLATION_REASON"].isna()
    ).sum()
)

# 4. Cancellation reason categories
print("\nCANCELLATION REASONS:")
print(df["CANCELLATION_REASON"].value_counts(dropna=False))

# 5. Airport code inconsistencies
print("\nNUMERIC ORIGIN AIRPORT CODES:")
print(df["ORIGIN_AIRPORT"].str.fullmatch(r"\d+").sum())

print("\nNUMERIC DESTINATION AIRPORT CODES:")
print(df["DESTINATION_AIRPORT"].str.fullmatch(r"\d+").sum())

# 6. Airport code formats by month
print("\nNUMERIC AIRPORT CODES BY MONTH:")
print(
    df["ORIGIN_AIRPORT"]
    .str.fullmatch(r"\d+")
    .groupby(df["MONTH"])
    .sum()
)

# 7. Negative delays
print("\nNEGATIVE DEPARTURE DELAYS:")
print(df["DEPARTURE_DELAY"].lt(0).sum())

print("\nNEGATIVE ARRIVAL DELAYS:")
print(df["ARRIVAL_DELAY"].lt(0).sum())

# 8. Midnight time values
print("\nMIDNIGHT TIME VALUES (2400):")
time_columns = [
    "SCHEDULED_DEPARTURE",
    "DEPARTURE_TIME",
    "WHEELS_OFF",
    "WHEELS_ON",
    "SCHEDULED_ARRIVAL",
    "ARRIVAL_TIME"
]

print(df[time_columns].eq(2400).sum())

# 9. Negative physical measurements
print("\nNEGATIVE PHYSICAL MEASUREMENTS:")
measurement_columns = [
    "DISTANCE",
    "AIR_TIME",
    "ELAPSED_TIME",
    "TAXI_IN",
    "TAXI_OUT",
    "SCHEDULED_TIME"
]

print(df[measurement_columns].lt(0).sum())

# 10. Missing delay causes for late flights
delay_columns = [
    "AIR_SYSTEM_DELAY",
    "SECURITY_DELAY",
    "AIRLINE_DELAY",
    "LATE_AIRCRAFT_DELAY",
    "WEATHER_DELAY"
]

late_flights = df["ARRIVAL_DELAY"].ge(15)

print("\nLATE FLIGHTS WITH MISSING DELAY CAUSES:")
print(df.loc[late_flights, delay_columns].isna().sum())

# 11. Detailed statistical summary
print("\nDETAILED STATISTICS:")
print(df.describe().T)

print("\nADVANCED INSPECTION COMPLETED!")
