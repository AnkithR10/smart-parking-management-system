
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "instance" / "parking.db"

connection = sqlite3.connect(DB_PATH)

# Enable foreign-key enforcement for this connection.
connection.execute("PRAGMA foreign_keys = ON")

print("FOREIGN KEY STATUS:")
print(connection.execute("PRAGMA foreign_keys").fetchone()[0])

print("\nTABLE RELATIONSHIPS:")

for table in [
    "parking_slots",
    "parking_sessions",
    "payments"
]:
    print(f"\n{table}:")
    for row in connection.execute(f"PRAGMA foreign_key_list({table})"):
        print(f"  {row[3]} -> {row[2]}.{row[4]}")

connection.close()
