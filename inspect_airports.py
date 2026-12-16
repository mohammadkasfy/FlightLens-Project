import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

airports = pd.read_csv(
    BASE_DIR / "data/raw/airports.csv"
)

print("\nFIRST FIVE AIRPORTS:")
print(airports.head().to_string())

print("\nCOLUMN NAMES:")
print(airports.columns.tolist())

print("\nDATASET SHAPE:")
print(airports.shape)

print("\nMISSING VALUES:")
print(airports.isna().sum())

print("\nDUPLICATE ROWS:")
print(airports.duplicated().sum())