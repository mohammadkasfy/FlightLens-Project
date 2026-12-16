
import pandas as pd
from pathlib import Path

# Locate the raw dataset
BASE_DIR = Path(__file__).resolve().parent
file_path = BASE_DIR / "data" / "raw" / "flights.csv"

# Check whether the file exists
print("File path:", file_path)
print("File exists:", file_path.exists())

if not file_path.exists():
    raise FileNotFoundError(f"Dataset not found: {file_path}")

# Load the original dataset
df = pd.read_csv(file_path, low_memory=False)

# Display the first five records
print("\nFIRST FIVE ROWS:")
print(df.head())

# Dataset dimensions
print("\nDATASET SHAPE:")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

# Column names
print("\nCOLUMN NAMES:")
print(df.columns.tolist())

# Data types
print("\nDATA TYPES:")
print(df.dtypes)

# Missing values
print("\nMISSING VALUES:")
print(df.isna().sum())

# Missing value percentages
print("\nMISSING VALUE PERCENTAGES:")
print((df.isna().mean() * 100).round(2))

# Duplicate records
print("\nDUPLICATE ROWS:")
print(df.duplicated().sum())

# Statistical summary
print("\nSTATISTICAL SUMMARY:")
print(df.describe())

print("\nDATA INSPECTION COMPLETED!")
