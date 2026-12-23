import sqlite3
import pandas as pd
import os

class ApplianceAnalyzer:

    def __init__(self):
        os.makedirs("database", exist_ok=True)
        self.db_path = "database/electricity.db"
        self.create_table()

    def create_table(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS appliances (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    billing_month TEXT NOT NULL,
                    appliance_name TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    wattage REAL NOT NULL,
                    hours_per_day REAL NOT NULL,
                    days_used INTEGER NOT NULL,
                    units REAL NOT NULL
                )
            """)

    def calculate_units(self, quantity, wattage, hours, days):
        return (quantity * wattage * hours * days) / 1000

    def add_appliance(self, month, name, quantity, wattage, hours, days):
        if quantity <= 0 or wattage <= 0:
            raise ValueError("Quantity and wattage must be positive.")

        if not 0 < hours <= 24 or not 1 <= days <= 31:
            raise ValueError("Enter valid operating hours and days.")

        units = self.calculate_units(quantity, wattage, hours, days)

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO appliances
                (billing_month, appliance_name, quantity,
                 wattage, hours_per_day, days_used, units)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (month, name, quantity, wattage, hours, days, units))

    def get_appliances(self, month):
        with sqlite3.connect(self.db_path) as conn:
            return pd.read_sql_query(
                "SELECT * FROM appliances WHERE billing_month = ?",
                conn,
                params=(month,)
            )

    def delete_appliance(self, appliance_id):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "DELETE FROM appliances WHERE id = ?",
                (appliance_id,)
            )
