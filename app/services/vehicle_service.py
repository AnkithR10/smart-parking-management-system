
from app.database.db import get_db


def get_all_vehicles(search_query=""):
    """
    Retrieve registered vehicles.

    Search by registration number or owner name
    when a search query is provided.
    """
    db = get_db()

    if search_query:
        search_value = f"%{search_query.strip()}%"

        vehicles = db.execute("""
            SELECT
                vehicle_id,
                registration_number,
                owner_name,
                phone_number,
                vehicle_type
            FROM vehicles
            WHERE registration_number LIKE ?
               OR owner_name LIKE ?
            ORDER BY vehicle_id DESC
        """, (
            search_value,
            search_value
        )).fetchall()

    else:
        vehicles = db.execute("""
            SELECT
                vehicle_id,
                registration_number,
                owner_name,
                phone_number,
                vehicle_type
            FROM vehicles
            ORDER BY vehicle_id DESC
        """).fetchall()

    return vehicles


def get_vehicle_stats():
    """
    Retrieve database-wide vehicle statistics.

    These statistics remain unchanged when the
    vehicle list is filtered by a search query.
    """
    db = get_db()

    stats = db.execute("""
        SELECT
            COUNT(*) AS total_vehicles,

            SUM(
                CASE
                    WHEN vehicle_type = 'CAR' THEN 1
                    ELSE 0
                END
            ) AS total_cars,

            SUM(
                CASE
                    WHEN vehicle_type = 'BIKE' THEN 1
                    ELSE 0
                END
            ) AS total_bikes,

            SUM(
                CASE
                    WHEN vehicle_type = 'EV' THEN 1
                    ELSE 0
                END
            ) AS total_evs

        FROM vehicles
    """).fetchone()

    return {
        "total_vehicles": stats["total_vehicles"] or 0,
        "total_cars": stats["total_cars"] or 0,
        "total_bikes": stats["total_bikes"] or 0,
        "total_evs": stats["total_evs"] or 0
    }


def get_vehicle_by_id(vehicle_id):
    """Retrieve one vehicle using its database ID."""

    db = get_db()

    return db.execute("""
        SELECT
            vehicle_id,
            registration_number,
            owner_name,
            phone_number,
            vehicle_type
        FROM vehicles
        WHERE vehicle_id = ?
    """, (vehicle_id,)).fetchone()


def create_vehicle(
    registration_number,
    owner_name,
    phone_number,
    vehicle_type
):
    """Register a new vehicle."""

    db = get_db()

    cursor = db.execute("""
        INSERT INTO vehicles (
            registration_number,
            owner_name,
            phone_number,
            vehicle_type
        )
        VALUES (?, ?, ?, ?)
    """, (
        registration_number,
        owner_name,
        phone_number,
        vehicle_type
    ))

    db.commit()

    return cursor.lastrowid


def update_vehicle(
    vehicle_id,
    registration_number,
    owner_name,
    phone_number,
    vehicle_type
):
    """Update an existing vehicle."""

    db = get_db()

    cursor = db.execute("""
        UPDATE vehicles
        SET
            registration_number = ?,
            owner_name = ?,
            phone_number = ?,
            vehicle_type = ?
        WHERE vehicle_id = ?
    """, (
        registration_number,
        owner_name,
        phone_number,
        vehicle_type,
        vehicle_id
    ))

    db.commit()

    return cursor.rowcount > 0


def delete_vehicle(vehicle_id):
    """
    Delete a vehicle only if it has no parking-session history.

    Returns:
        (True, message) if deletion succeeds.
        (False, message) otherwise.
    """

    db = get_db()

    vehicle = db.execute("""
        SELECT vehicle_id
        FROM vehicles
        WHERE vehicle_id = ?
    """, (vehicle_id,)).fetchone()

    if vehicle is None:
        return False, "Vehicle not found."

    existing_session = db.execute("""
        SELECT session_id
        FROM parking_sessions
        WHERE vehicle_id = ?
        LIMIT 1
    """, (vehicle_id,)).fetchone()

    if existing_session is not None:
        return (
            False,
            "This vehicle cannot be deleted because it has parking-session history."
        )

    db.execute("""
        DELETE FROM vehicles
        WHERE vehicle_id = ?
    """, (vehicle_id,))

    db.commit()

    return True, "Vehicle deleted successfully."
