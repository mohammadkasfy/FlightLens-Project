from database import get_connection

conn = get_connection()

try:
    cursor = conn.cursor()

    # Verify imported records
    print("DATABASE VERIFICATION")
    print("-" * 40)

    for table in ["airlines", "airports", "flights"]:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]

        print(f"{table}: {count:,}")

    # Verify flight statuses
    cursor.execute("""
        SELECT flight_status, COUNT(*)
        FROM flights
        GROUP BY flight_status;
    """)

    print("\nFLIGHT STATUS VERIFICATION")

    for status, count in cursor.fetchall():
        print(f"{status}: {count:,}")

    # Create indexes
    print("\nCreating indexes...")

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_flight_date
        ON flights(flight_date);

        CREATE INDEX IF NOT EXISTS idx_airline
        ON flights(airline);

        CREATE INDEX IF NOT EXISTS idx_origin
        ON flights(origin_airport);

        CREATE INDEX IF NOT EXISTS idx_destination
        ON flights(destination_airport);
    """)

    # Update database statistics
    cursor.execute("ANALYZE flights;")

    conn.commit()

    print("\nDatabase optimization completed!")

except Exception as e:
    conn.rollback()
    print("Error:", e)

finally:
    conn.close()