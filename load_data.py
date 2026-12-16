import pandas as pd
import pyarrow.parquet as pq
from pathlib import Path
from io import StringIO
from psycopg2 import sql
from database import get_connection

BASE_DIR = Path(__file__).resolve().parent
CLEANED_DIR = BASE_DIR / "data" / "cleaned"


def copy_dataframe(cursor, df, table):
    buffer = StringIO()

    df.to_csv(
        buffer,
        index=False,
        header=False,
        na_rep=r"\N"
    )

    buffer.seek(0)

    query = sql.SQL(
        "COPY {} ({}) FROM STDIN WITH (FORMAT CSV, NULL '\\N')"
    ).format(
        sql.Identifier(table),
        sql.SQL(", ").join(
            sql.Identifier(col) for col in df.columns
        )
    )

    cursor.copy_expert(query.as_string(cursor), buffer)


def load_data():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        # Prevent duplicate imports
        for table in ["airlines", "airports", "flights"]:
            cursor.execute(
                sql.SQL("SELECT EXISTS (SELECT 1 FROM {})")
                .format(sql.Identifier(table))
            )

            if cursor.fetchone()[0]:
                raise ValueError(
                    f"Table {table} already contains data."
                )

        # Load airlines
        airlines = pd.read_parquet(
            CLEANED_DIR / "airlines_final.parquet"
        )

        airlines = airlines.rename(columns={
            "iata_code": "airline_code",
            "airline": "airline_name"
        })

        copy_dataframe(cursor, airlines, "airlines")
        print("Airlines loaded:", len(airlines))

        # Load airports
        airports = pd.read_parquet(
            CLEANED_DIR / "airports_final.parquet"
        )

        airports = airports.rename(columns={
            "iata_code": "airport_code",
            "airport": "airport_name"
        })

        copy_dataframe(cursor, airports, "airports")
        print("Airports loaded:", len(airports))

        # Load flights in batches
        parquet_file = pq.ParquetFile(
            CLEANED_DIR / "flights_final.parquet"
        )

        total_rows = 0

        for batch in parquet_file.iter_batches(
            batch_size=100000
        ):
            df = batch.to_pandas()

            # Convert whole-number floats to nullable integers
            for col in df.select_dtypes(
                include=["float"]
            ).columns:

                values = df[col].dropna()

                if not values.mod(1).eq(0).all():
                    raise ValueError(
                        f"Unexpected decimal values in {col}"
                    )

                df[col] = df[col].astype("Int64")

            copy_dataframe(cursor, df, "flights")

            total_rows += len(df)

            print(f"Flights loaded: {total_rows:,}")

        if total_rows != parquet_file.metadata.num_rows:
            raise ValueError("Imported row count mismatch.")

        conn.commit()

        print("\nAll datasets imported successfully!")

    except Exception as e:
        conn.rollback()
        print("Import failed:", e)

    finally:
        conn.close()


if __name__ == "__main__":
    load_data()