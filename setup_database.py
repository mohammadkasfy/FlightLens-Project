from database import get_connection
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

conn = get_connection()

try:
    cursor = conn.cursor()

    schema = (BASE_DIR / "schema.sql").read_text(
        encoding="utf-8"
    )

    cursor.execute(schema)
    conn.commit()

    print("Database tables created successfully!")

except Exception as e:
    conn.rollback()
    print("Error:", e)

finally:
    conn.close()