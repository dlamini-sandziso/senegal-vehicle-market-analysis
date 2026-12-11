
import sqlite3
import pandas as pd

DB_NAME = "senegal_vehicles.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


# Create four tables using the actual CSV structures
def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # Cleaned Dakar-Auto
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dakar_auto_cleaned (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT,
            model TEXT,
            model_year INTEGER,
            condition TEXT,
            price REAL,
            mileage REAL,
            transmission TEXT,
            fuel TEXT,
            owner TEXT,
            image_url TEXT,
            category TEXT
        )
    """)

    # Cleaned Gaaraas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS gaaraas_cleaned (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT,
            model TEXT,
            model_year INTEGER,
            price REAL,
            mileage REAL,
            gearbox TEXT,
            region TEXT,
            source TEXT
        )
    """)

    # Raw Dakar-Auto
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dakar_auto_raw (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            web_scraper_order TEXT,
            web_scraper_start_url TEXT,
            pagination TEXT,
            vehicle_title TEXT,
            condition TEXT,
            price TEXT,
            mileage TEXT,
            transmission TEXT,
            fuel TEXT,
            "owner(seller)" TEXT,
            image1 TEXT,
            vihicle_category TEXT
        )
    """)

    # Raw Gaaraas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS gaaraas_raw (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            web_scraper_order TEXT,
            web_scraper_start_url TEXT,
            pagiantion TEXT,
            vehicle_title TEXT,
            price TEXT,
            mileage TEXT,
            gearbox TEXT,
            region TEXT
        )
    """)

    conn.commit()
    conn.close()


# Insert records without replacing table structures
def insert_data(dataframe, table_name):

    allowed_tables = [
        "dakar_auto_cleaned",
        "gaaraas_cleaned",
        "dakar_auto_raw",
        "gaaraas_raw"
    ]

    if table_name not in allowed_tables:
        raise ValueError("Invalid table name")

    conn = get_connection()

    # Remove old records before importing updated data
    conn.execute(f"DELETE FROM {table_name}")

    dataframe.to_sql(
        table_name,
        conn,
        if_exists="append",
        index=False
    )

    conn.commit()
    conn.close()


# Read records
def read_data(table_name):

    allowed_tables = [
        "dakar_auto_cleaned",
        "gaaraas_cleaned",
        "dakar_auto_raw",
        "gaaraas_raw"
    ]

    if table_name not in allowed_tables:
        raise ValueError("Invalid table name")

    conn = get_connection()

    df = pd.read_sql_query(
        f"SELECT * FROM {table_name}",
        conn
    )

    conn.close()

    return df


# Count records
def count_records(table_name):

    allowed_tables = [
        "dakar_auto_cleaned",
        "gaaraas_cleaned",
        "dakar_auto_raw",
        "gaaraas_raw"
    ]

    if table_name not in allowed_tables:
        raise ValueError("Invalid table name")

    conn = get_connection()

    count = pd.read_sql_query(
        f"SELECT COUNT(*) AS total FROM {table_name}",
        conn
    ).iloc[0, 0]

    conn.close()

    return count

