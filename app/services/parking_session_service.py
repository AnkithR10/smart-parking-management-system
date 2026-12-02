
import math
from datetime import datetime, timezone

from app.database.db import get_db


def get_entry_form_data():
    db = get_db()

    vehicles = db.execute("""
        SELECT vehicle_id, registration_number, owner_name, vehicle_type
        FROM vehicles
        ORDER BY registration_number
    """).fetchall()

    users = db.execute("""
        SELECT user_id, full_name, username, role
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
        FROM parking_slots ps
        INNER JOIN parking_areas pa ON pa.area_id = ps.area_id
        WHERE ps.slot_status = 'ACTIVE'
          AND NOT EXISTS (
              SELECT 1
              FROM parking_sessions sess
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
    db = get_db()

    try:
        vehicle_id = int(vehicle_id)
        slot_id = int(slot_id)
        user_id = int(user_id)
    except (TypeError, ValueError):
        raise ValueError(
            "Please select a valid vehicle, parking slot, and operator."
        )

    vehicle = db.execute("""
        SELECT vehicle_id, vehicle_type
        FROM vehicles
        WHERE vehicle_id = ?
    """, (vehicle_id,)).fetchone()

    if vehicle is None:
        raise ValueError("The selected vehicle does not exist.")

    operator = db.execute("""
        SELECT user_id
        FROM users
        WHERE user_id = ? AND is_active = 1
    """, (user_id,)).fetchone()

    if operator is None:
        raise ValueError(
            "The selected operator is not active or does not exist."
        )

    slot = db.execute("""
        SELECT slot_id, supported_vehicle_type, slot_status
        FROM parking_slots
        WHERE slot_id = ?
    """, (slot_id,)).fetchone()

    if slot is None:
        raise ValueError("The selected parking slot does not exist.")

    if slot["slot_status"] != "ACTIVE":
        raise ValueError("The selected parking slot is not active.")

    supported_type = slot["supported_vehicle_type"]

    if supported_type not in ("ANY", vehicle["vehicle_type"]):
        raise ValueError(
            "This parking slot does not support the selected vehicle type."
        )

    active_vehicle = db.execute("""
        SELECT session_id
        FROM parking_sessions
        WHERE vehicle_id = ?
          AND session_status = 'ACTIVE'
    """, (vehicle_id,)).fetchone()

    if active_vehicle:
        raise ValueError(
            "This vehicle already has an active parking session."
        )

    active_slot = db.execute("""
        SELECT session_id
        FROM parking_sessions
        WHERE slot_id = ?
          AND session_status = 'ACTIVE'
    """, (slot_id,)).fetchone()

    if active_slot:
        raise ValueError("This parking slot is already occupied.")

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

    except Exception as error:
        raise ValueError(
            "Unable to create the parking session. "
            "Please verify the selected details."
        ) from error


def get_active_parking_sessions():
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
        FROM parking_sessions sess
        INNER JOIN vehicles v
            ON v.vehicle_id = sess.vehicle_id
        INNER JOIN parking_slots ps
            ON ps.slot_id = sess.slot_id
        INNER JOIN parking_areas pa
            ON pa.area_id = ps.area_id
        INNER JOIN users u
            ON u.user_id = sess.user_id
        WHERE sess.session_status = 'ACTIVE'
        ORDER BY sess.entry_time DESC
    """).fetchall()


def complete_parking_session(session_id, payment_method):
    db = get_db()

    allowed_payment_methods = ("CASH", "UPI", "CARD", "ONLINE")
    payment_method = str(payment_method or "").strip().upper()

    if payment_method not in allowed_payment_methods:
        raise ValueError("Please select a valid payment method.")

    try:
        session_id = int(session_id)
    except (TypeError, ValueError):
        raise ValueError("Invalid parking session.")

    session = db.execute("""
        SELECT
            sess.session_id,
            sess.entry_time,
            sess.session_status,
            pa.hourly_rate
        FROM parking_sessions sess
        INNER JOIN parking_slots ps
            ON ps.slot_id = sess.slot_id
        INNER JOIN parking_areas pa
            ON pa.area_id = ps.area_id
        WHERE sess.session_id = ?
    """, (session_id,)).fetchone()

    if session is None:
        raise ValueError("Parking session not found.")

    if session["session_status"] != "ACTIVE":
        raise ValueError(
            "This parking session has already been completed."
        )

    if session["entry_time"] is None:
        raise ValueError(
            "The parking session has no recorded entry time."
        )

    try:
        entry_time = datetime.strptime(
            session["entry_time"],
            "%Y-%m-%d %H:%M:%S"
        ).replace(tzinfo=timezone.utc)

    except ValueError as error:
        raise ValueError(
            "The recorded entry time has an invalid format."
        ) from error

    exit_time = datetime.now(timezone.utc).replace(microsecond=0)

    duration_seconds = max(
        0,
        (exit_time - entry_time).total_seconds()
    )

    # Billing policy: Per started hour, minimum one hour.
    billable_hours = max(
        1,
        math.ceil(duration_seconds / 3600)
    )

    hourly_rate = float(session["hourly_rate"])
    total_amount = round(hourly_rate * billable_hours, 2)

    exit_time_string = exit_time.strftime("%Y-%m-%d %H:%M:%S")

    # Cash is considered collected immediately.
    # Digital payments require subsequent confirmation.
    payment_status = (
        "PAID" if payment_method == "CASH" else "PENDING"
    )

    try:
        with db:
            update_cursor = db.execute("""
                UPDATE parking_sessions
                SET
                    exit_time = ?,
                    total_amount = ?,
                    session_status = 'COMPLETED'
                WHERE session_id = ?
                  AND session_status = 'ACTIVE'
            """, (
                exit_time_string,
                total_amount,
                session_id
            ))

            if update_cursor.rowcount != 1:
                raise ValueError(
                    "This session is no longer active. "
                    "Refresh the page and try again."
                )

            db.execute("""
                INSERT INTO payments (
                    session_id,
                    amount,
                    payment_method,
                    payment_status
                )
                VALUES (?, ?, ?, ?)
            """, (
                session_id,
                total_amount,
                payment_method,
                payment_status
            ))

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            "Unable to complete the parking session. "
            "No changes were saved."
        ) from error

    return {
        "session_id": session_id,
        "exit_time": exit_time_string,
        "billable_hours": billable_hours,
        "hourly_rate": hourly_rate,
        "total_amount": total_amount,
        "payment_method": payment_method,
        "payment_status": payment_status
    }
