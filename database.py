import sqlite3
import pandas as pd


# ---------------------------
# CONNECTION
# ---------------------------
def create_connection():
    return sqlite3.connect("disaster.db", check_same_thread=False)


# ---------------------------
# CREATE TABLES
# ---------------------------
def create_tables():
    with create_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT,
            type TEXT,
            severity TEXT,
            resources TEXT,
            quantity INTEGER,
            status TEXT
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS drones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            latitude REAL,
            longitude REAL,
            payload TEXT,
            status TEXT
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            quantity INTEGER,
            location TEXT
        )
        """)


# ---------------------------
# INSERT SAMPLE DATA (SAFE)
# ---------------------------
def insert_sample_data():
    with create_connection() as conn:
        cursor = conn.cursor()

        # Prevent duplicate insertion
        cursor.execute("SELECT COUNT(*) FROM incidents")
        if cursor.fetchone()[0] > 0:
            return

        cursor.execute("""
        INSERT INTO incidents (location, type, severity, resources, quantity, status)
        VALUES 
        ('Zone A', 'Flood', 'High', 'Food, Water', 100, 'Pending'),
        ('Zone B', 'Fire', 'Medium', 'Medical', 50, 'In Progress')
        """)

        cursor.execute("""
        INSERT INTO drones (name, latitude, longitude, payload, status)
        VALUES 
        ('D1', 20.2, 85.7, 'Food', 'En Route'),
        ('D2', 20.8, 85.5, 'Medical', 'Idle')
        """)

        cursor.execute("""
        INSERT INTO resources (name, quantity, location, latitude, longitude)
        VALUES
        ('Food', 200, 'Bhubaneswar', 20.2961, 85.8245),
        ('Water', 150, 'Cuttack', 20.4625, 85.8830),
        ('Medical', 100, 'Puri', 19.8135, 85.8312)
        """)


# ---------------------------
# FETCH DATA (RETURN DATAFRAME)
# ---------------------------
def get_incidents():
    with create_connection() as conn:
        return pd.read_sql_query("SELECT * FROM incidents", conn)


def get_drones():
    with create_connection() as conn:
        return pd.read_sql_query("SELECT * FROM drones", conn)


def get_resources():
    with create_connection() as conn:
        return pd.read_sql_query("SELECT * FROM resources", conn)