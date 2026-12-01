
import sqlite3

from app.database.db import get_db


def get_entry_form_data():
    """Fetch registered vehicles, active users and available parking slots."""

    db = get_db()

    vehicles = db.execute("""
        SELECT
            vehicle_id,
            registration_number,
            owner_name,
            vehicle_type
        FROM vehicles
        ORDER BY registration_number
    """).fetchall()

    users = db.execute("""
        SELECT
            user_id,
            full_name,
            username,
            role
        FROM users
        WHERE is_active = 1
        ORDER BY full_name
    """).fetchall()

    available_slots = db.execute("""
        SELECT
            ps.slot_id,
            ps.slot_number,
            ps.supported_vehicle_type,
            pa.area_id,
            pa.area_name,
            pa.hourly_rate
        FROM parking_slots AS ps
        INNER JOIN parking_areas AS pa
            ON pa.area_id = ps.area_id
        WHERE ps.slot_status = 'ACTIVE'
          AND NOT EXISTS (
              SELECT 1
              FROM parking_sessions AS sess
              WHERE sess.slot_id = ps.slot_id
                AND sess.session_status = 'ACTIVE'
          )
        ORDER BY pa.area_name, ps.slot_number
    """).fetchall()

    return {
        "vehicles": vehicles,
        "users": users,
        "available_slots": available_slots
    }


def create_parking_session(vehicle_id, slot_id, user_id):
    """Create a parking session after validating vehicle, slot and operator."""

    db = get_db()

    try:
        vehicle_id = int(vehicle_id)
        slot_id = int(slot_id)
        user_id = int(user_id)
    except (TypeError, ValueError):
        raise ValueError("Please select a valid vehicle, slot and operator.")

    vehicle = db.execute("""
        SELECT
            vehicle_id,
            registration_number,
            vehicle_type
        FROM vehicles
        WHERE vehicle_id = ?
    """, (vehicle_id,)).fetchone()

    if vehicle is None:
        raise ValueError("The selected vehicle is not registered.")

    operator = db.execute("""
        SELECT user_id
        FROM users
        WHERE user_id = ?
          AND is_active = 1
    """, (user_id,)).fetchone()

    if operator is None:
        raise ValueError("The selected operator is invalid or inactive.")

    slot = db.execute("""
        SELECT
            ps.slot_id,
            ps.slot_number,
            ps.supported_vehicle_type,
            ps.slot_status,
            pa.area_name
        FROM parking_slots AS ps
        INNER JOIN parking_areas AS pa
            ON pa.area_id = ps.area_id
        WHERE ps.slot_id = ?
    """, (slot_id,)).fetchone()

    if slot is None:
        raise ValueError("The selected parking slot does not exist.")

    if slot["slot_status"] != "ACTIVE":
        raise ValueError("The selected parking slot is under maintenance.")

    supported_type = slot["supported_vehicle_type"]
    actual_type = vehicle["vehicle_type"]

    if supported_type != "ANY" and supported_type != actual_type:
        raise ValueError(
            f"This slot supports {supported_type} vehicles, "
            f"not {actual_type} vehicles."
        )

    existing_session = db.execute("""
        SELECT session_id
        FROM parking_sessions
        WHERE vehicle_id = ?
          AND session_status = 'ACTIVE'
    """, (vehicle_id,)).fetchone()

    if existing_session:
        raise ValueError(
            f"Vehicle {vehicle['registration_number']} "
            "already has an active parking session."
        )

    occupied_slot = db.execute("""
        SELECT session_id
        FROM parking_sessions
        WHERE slot_id = ?
          AND session_status = 'ACTIVE'
    """, (slot_id,)).fetchone()

    if occupied_slot:
        raise ValueError("The selected parking slot is already occupied.")

    try:
        with db:
            cursor = db.execute("""
                INSERT INTO parking_sessions (
                    vehicle_id,
                    slot_id,
                    user_id,
                    entry_time,
                    session_status
                )
                VALUES (?, ?, ?, CURRENT_TIMESTAMP, 'ACTIVE')
            """, (vehicle_id, slot_id, user_id))

            session_id = cursor.lastrowid

        return session_id

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "The parking session could not be created. "
            "The vehicle or slot may already have an active session."
        ) from error


def get_active_parking_sessions():
    """Return all currently active parking sessions."""

    db = get_db()

    return db.execute("""
        SELECT
            sess.session_id,
            sess.entry_time,
            v.registration_number,
            v.owner_name,
            v.vehicle_type,
            ps.slot_number,
            pa.area_name,
            pa.hourly_rate,
            u.full_name AS operator_name
        FROM parking_sessions AS sess
        INNER JOIN vehicles AS v
            ON v.vehicle_id = sess.vehicle_id
        INNER JOIN parking_slots AS ps
            ON ps.slot_id = sess.slot_id
        INNER JOIN parking_areas AS pa
            ON pa.area_id = ps.area_id
        INNER JOIN users AS u
            ON u.user_id = sess.user_id
        WHERE sess.session_status = 'ACTIVE'
        ORDER BY sess.entry_time DESC
    """).fetchall()
