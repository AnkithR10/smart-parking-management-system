
import sqlite3
from pathlib import Path


# --------------------------------------------------
# PATH CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

SCHEMA_PATH = BASE_DIR / "app" / "database" / "schema.sql"

TEST_DB_PATH = BASE_DIR / "tests" / "parking_test.db"


# --------------------------------------------------
# CREATE TEST DATABASE
# --------------------------------------------------

def create_test_database():

    # Verify that the schema file exists.
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Database schema not found: {SCHEMA_PATH}"
        )

    # Only remove the dedicated test database.
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()

    connection = sqlite3.connect(TEST_DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        schema = SCHEMA_PATH.read_text(encoding="utf-8")

        connection.executescript(schema)

        print("Test database schema created.")

        # --------------------------------------------------
        # INSERT ADMIN USER
        # --------------------------------------------------

        cursor = connection.execute("""
            INSERT INTO users (
                full_name,
                username,
                password_hash,
                role
            )
            VALUES (?, ?, ?, ?)
        """, (
            "Test Administrator",
            "test_admin",
            "TEST_ONLY_NOT_A_REAL_PASSWORD_HASH",
            "ADMIN"
        ))

        user_id = cursor.lastrowid

        # --------------------------------------------------
        # INSERT PARKING AREAS
        # --------------------------------------------------

        areas = [
            ("North Parking", "North campus parking facility", 30.0),
            ("South Parking", "South campus parking facility", 40.0)
        ]

        area_ids = []

        for area_name, description, hourly_rate in areas:

            cursor = connection.execute("""
                INSERT INTO parking_areas (
                    area_name,
                    description,
                    hourly_rate
                )
                VALUES (?, ?, ?)
            """, (
                area_name,
                description,
                hourly_rate
            ))

            area_ids.append(cursor.lastrowid)

        # --------------------------------------------------
        # INSERT PARKING SLOTS
        # --------------------------------------------------

        slots = [
            (area_ids[0], "N001", "CAR"),
            (area_ids[0], "N002", "CAR"),
            (area_ids[0], "N003", "BIKE"),
            (area_ids[0], "N004", "BIKE"),
            (area_ids[0], "N005", "EV"),

            (area_ids[1], "S001", "CAR"),
            (area_ids[1], "S002", "CAR"),
            (area_ids[1], "S003", "BIKE"),
            (area_ids[1], "S004", "EV"),
            (area_ids[1], "S005", "ANY")
        ]

        slot_ids = []

        for area_id, slot_number, vehicle_type in slots:

            cursor = connection.execute("""
                INSERT INTO parking_slots (
                    area_id,
                    slot_number,
                    supported_vehicle_type,
                    slot_status
                )
                VALUES (?, ?, ?, 'ACTIVE')
            """, (
                area_id,
                slot_number,
                vehicle_type
            ))

            slot_ids.append(cursor.lastrowid)

        # --------------------------------------------------
        # INSERT VEHICLES
        # --------------------------------------------------

        vehicles = [
            ("KA09AB1234", "Test Owner One", "9000000001", "CAR"),
            ("KA09CD5678", "Test Owner Two", "9000000002", "BIKE"),
            ("KA09EF9012", "Test Owner Three", "9000000003", "EV")
        ]

        vehicle_ids = []

        for registration, owner, phone, vehicle_type in vehicles:

            cursor = connection.execute("""
                INSERT INTO vehicles (
                    registration_number,
                    owner_name,
                    phone_number,
                    vehicle_type
                )
                VALUES (?, ?, ?, ?)
            """, (
                registration,
                owner,
                phone,
                vehicle_type
            ))

            vehicle_ids.append(cursor.lastrowid)

        # --------------------------------------------------
        # INSERT PARKING SESSIONS
        # --------------------------------------------------

        sessions = [
            (
                vehicle_ids[0],
                slot_ids[0],
                user_id,
                "2026-12-01 09:00:00",
                None,
                0.0,
                "ACTIVE"
            ),
            (
                vehicle_ids[1],
                slot_ids[2],
                user_id,
                "2026-12-01 10:00:00",
                None,
                0.0,
                "ACTIVE"
            ),
            (
                vehicle_ids[2],
                slot_ids[5],
                user_id,
                "2026-12-01 08:00:00",
                "2026-12-01 09:30:00",
                60.0,
                "COMPLETED"
            )
        ]

        for session in sessions:

            connection.execute("""
                INSERT INTO parking_sessions (
                    vehicle_id,
                    slot_id,
                    user_id,
                    entry_time,
                    exit_time,
                    total_amount,
                    session_status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, session)

        connection.commit()

        print("\nTest data inserted successfully!")

        # --------------------------------------------------
        # VERIFY INSERTED RECORDS
        # --------------------------------------------------

        print("\nDATABASE RECORD COUNTS")

        tables = [
            "users",
            "parking_areas",
            "parking_slots",
            "vehicles",
            "parking_sessions"
        ]

        for table in tables:

            result = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {result}")

        # --------------------------------------------------
        # VERIFY DASHBOARD STATISTICS
        # --------------------------------------------------

        total_slots = connection.execute("""
            SELECT COUNT(*)
            FROM parking_slots
        """).fetchone()[0]

        available_slots = connection.execute("""
            SELECT COUNT(*)
            FROM parking_slots AS ps
            WHERE ps.slot_status = 'ACTIVE'
            AND NOT EXISTS (
                SELECT 1
                FROM parking_sessions AS sess
                WHERE sess.slot_id = ps.slot_id
                AND sess.session_status = 'ACTIVE'
            )
        """).fetchone()[0]

        occupied_slots = connection.execute("""
            SELECT COUNT(DISTINCT slot_id)
            FROM parking_sessions
            WHERE session_status = 'ACTIVE'
        """).fetchone()[0]

        active_sessions = connection.execute("""
            SELECT COUNT(*)
            FROM parking_sessions
            WHERE session_status = 'ACTIVE'
        """).fetchone()[0]

        print("\nDASHBOARD STATISTICS")

        print(f"Total Slots: {total_slots}")
        print(f"Available Slots: {available_slots}")
        print(f"Occupied Slots: {occupied_slots}")
        print(f"Active Sessions: {active_sessions}")

        print("\nTEST DATABASE LOCATION:")
        print(TEST_DB_PATH)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    create_test_database()
