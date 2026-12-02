import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "sales.db"


def create_database() -> None:
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                city TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                product TEXT NOT NULL,
                amount REAL NOT NULL,
                order_date TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers (id)
            )
            """
        )
        cursor.executemany(
            """
            INSERT OR REPLACE INTO customers (id, name, email, city)
            VALUES (?, ?, ?, ?)
            """,
            [
                (1, "Aarav Sharma", "aarav.sharma@example.com", "Mumbai"),
                (2, "Diya Verma", "diya.verma@example.com", "Delhi"),
                (3, "Arjun Reddy", "arjun.reddy@example.com", "Bangalore"),
                (4, "Ananya Iyer", "ananya.iyer@example.com", "Chennai"),
                (5, "Vivaan Patel", "vivaan.patel@example.com", "Hyderabad"),
            ],
        )
        cursor.executemany(
            """
            INSERT OR REPLACE INTO orders
                (id, customer_id, product, amount, order_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, 1, "Laptop", 74999.00, "2025-01-12"),
                (2, 2, "Phone", 32999.00, "2025-01-15"),
                (3, 3, "Tablet", 24999.00, "2025-01-18"),
                (4, 4, "Phone", 45999.00, "2025-02-02"),
                (5, 5, "Laptop", 89999.00, "2025-02-10"),
                (6, 1, "Tablet", 19999.00, "2025-02-14"),
                (7, 2, "Laptop", 68999.00, "2025-03-01"),
                (8, 3, "Phone", 27999.00, "2025-03-08"),
                (9, 4, "Tablet", 31999.00, "2025-03-16"),
                (10, 5, "Phone", 38999.00, "2025-03-22"),
            ],
        )
        connection.commit()

    print(f"Created database at {DB_PATH}")


if __name__ == "__main__":
    create_database()
