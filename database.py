import psycopg2
from getpass import getpass

def get_connection():
    return psycopg2.connect(
        host="localhost",
        database="flightlens",
        user="postgres",
        password=getpass("PostgreSQL password: "),
        port=5432
    )

if __name__ == "__main__":
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT current_database();")

        print("Connected successfully!")
        print("Database:", cursor.fetchone()[0])

        cursor.close()
        conn.close()

    except psycopg2.Error as e:
        print("Connection failed:", e)

import psycopg2
import os
from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT")
    )

if __name__ == "__main__":
    try:
        conn = get_connection()
        print("Connected successfully!")
        conn.close()

    except psycopg2.Error as e:
        print("Connection failed:", e)        