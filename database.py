import sqlite3
from config import DB_FILE

def get_connection():
    return sqlite3.connect(DB_FILE)

def init_db():
    """Initializes tables for drivers and trip transactions."""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS drivers (
                driver_id INTEGER PRIMARY KEY AUTOINCREMENT,
                body_number TEXT UNIQUE NOT NULL,
                driver_name TEXT NOT NULL,
                status TEXT DEFAULT 'Available'
            )
        """)
        
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trips (
                trip_id INTEGER PRIMARY KEY AUTOINCREMENT,
                driver_body TEXT NOT NULL,
                destination TEXT NOT NULL,
                distance_km REAL NOT NULL,
                passenger_type TEXT NOT NULL,
                total_fare REAL NOT NULL,
                dispatched_at TIMESTAMP DEFAULT (datetime('now', 'localtime'))
            )
        """)
        
        
        cursor.execute("SELECT COUNT(*) FROM drivers")
        if cursor.fetchone()[0] == 0:
            sample_drivers = [
                ("1", "Pito Garcia", "Available"),
                ("2", "Bon Marius", "Available"),
                ("3", "Gamulo Domingo", "Available"),
                ("4", "Jantel Daive", "Available")
            ]
            cursor.executemany(
                "INSERT INTO drivers (body_number, driver_name, status) VALUES (?, ?, ?)",
                sample_drivers
            )
        conn.commit()

def get_available_drivers():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT body_number, driver_name FROM drivers WHERE status = 'Available'")
        return cursor.fetchall()

def get_all_drivers():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT driver_id, body_number, driver_name, status FROM drivers ORDER BY driver_id ASC")
        return cursor.fetchall()

def add_driver(body_number, driver_name):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO drivers (body_number, driver_name) VALUES (?, ?)", (body_number, driver_name))
        conn.commit()

def update_driver_status_by_id(driver_id, new_status):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE drivers SET status = ? WHERE driver_id = ?", (new_status, driver_id))
        conn.commit()

def update_driver(driver_id, body_number, driver_name):
    clean_body = body_number.strip().upper()
    clean_name = driver_name.strip()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM drivers WHERE UPPER(TRIM(body_number)) = ? AND driver_id != ?",
            (clean_body, driver_id)
        )
        if cursor.fetchone():
            raise ValueError(f"Body #{clean_body} is already registered to another driver.")
            
        cursor.execute(
            "UPDATE drivers SET body_number = ?, driver_name = ? WHERE driver_id = ?",
            (clean_body, clean_name, driver_id)
        )
        conn.commit()

def delete_driver(driver_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM drivers WHERE driver_id = ?", (driver_id,))
        conn.commit()

def log_trip(body_number, destination, distance_km, passenger_type, fare):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO trips (driver_body, destination, distance_km, passenger_type, total_fare, dispatched_at)
            VALUES (?, ?, ?, ?, ?, datetime('now', 'localtime'))
        """, (body_number, destination, distance_km, passenger_type, fare))
        conn.commit()

def get_all_trips(search_query=""):
    with get_connection() as conn:
        cursor = conn.cursor()
        if search_query:
            param = f"%{search_query}%"
            cursor.execute("""
                SELECT trip_id, driver_body, destination, distance_km, passenger_type, total_fare, dispatched_at 
                FROM trips 
                WHERE destination LIKE ? OR driver_body LIKE ?
                ORDER BY trip_id DESC
            """, (param, param))
        else:
            cursor.execute("""
                SELECT trip_id, driver_body, destination, distance_km, passenger_type, total_fare, dispatched_at 
                FROM trips 
                ORDER BY trip_id DESC
            """)
        return cursor.fetchall()

def delete_trip(trip_id):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM trips WHERE trip_id = ?", (trip_id,))
        conn.commit()