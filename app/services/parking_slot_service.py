
import sqlite3

from app.database.db import get_db


VALID_VEHICLE_TYPES = {
    "CAR",
    "BIKE",
    "EV",
    "ANY"
}

VALID_SLOT_STATUSES = {
    "ACTIVE",
    "MAINTENANCE"
}


def get_all_parking_areas():
    """Return all registered parking areas."""

    db = get_db()

    return db.execute("""
        SELECT
            area_id,
            area_name
        FROM parking_areas
        ORDER BY area_name
    """).fetchall()


def get_all_parking_slots():
    """Return all parking slots with their parking area details."""

    db = get_db()

    return db.execute("""
        SELECT
            ps.slot_id,
            ps.slot_number,
            ps.supported_vehicle_type,
            ps.slot_status,
            pa.area_id,
            pa.area_name
        FROM parking_slots AS ps
        INNER JOIN parking_areas AS pa
            ON ps.area_id = pa.area_id
        ORDER BY
            pa.area_name,
            ps.slot_number
    """).fetchall()


def get_parking_slot_summary():
    """Return total, active and maintenance slot counts."""

    db = get_db()

    summary = db.execute("""
        SELECT
            COUNT(*) AS total_slots,

            SUM(
                CASE
                    WHEN slot_status = 'ACTIVE'
                    THEN 1 ELSE 0
                END
            ) AS active_slots,

            SUM(
                CASE
                    WHEN slot_status = 'MAINTENANCE'
                    THEN 1 ELSE 0
                END
            ) AS maintenance_slots

        FROM parking_slots
    """).fetchone()

    return {
        "total_slots": summary["total_slots"] or 0,
        "active_slots": summary["active_slots"] or 0,
        "maintenance_slots": summary["maintenance_slots"] or 0
    }


def create_parking_slot(
    area_id,
    slot_number,
    vehicle_type,
    slot_status="ACTIVE"
):
    """Create one parking slot."""

    db = get_db()

    slot_number = slot_number.strip().upper()
    vehicle_type = vehicle_type.strip().upper()
    slot_status = slot_status.strip().upper()

    if not slot_number:
        raise ValueError("Slot number is required.")

    if vehicle_type not in VALID_VEHICLE_TYPES:
        raise ValueError("Invalid vehicle type.")

    if slot_status not in VALID_SLOT_STATUSES:
        raise ValueError("Invalid slot status.")

    with db:
        db.execute("""
            INSERT INTO parking_slots (
                area_id,
                slot_number,
                supported_vehicle_type,
                slot_status
            )
            VALUES (?, ?, ?, ?)
        """, (
            area_id,
            slot_number,
            vehicle_type,
            slot_status
        ))


def create_bulk_parking_slots(
    area_id,
    prefix,
    start_number,
    end_number,
    vehicle_type,
    slot_status="ACTIVE",
    number_width=2
):
    """Generate and insert multiple parking slots atomically."""

    db = get_db()

    prefix = prefix.strip().upper()
    vehicle_type = vehicle_type.strip().upper()
    slot_status = slot_status.strip().upper()

    if vehicle_type not in VALID_VEHICLE_TYPES:
        raise ValueError("Invalid vehicle type.")

    if slot_status not in VALID_SLOT_STATUSES:
        raise ValueError("Invalid slot status.")

    if start_number < 1:
        raise ValueError("Starting number must be at least 1.")

    if end_number < start_number:
        raise ValueError(
            "Ending number must be greater than or equal to starting number."
        )

    if number_width < 1 or number_width > 6:
        raise ValueError("Number width must be between 1 and 6.")

    if not prefix and number_width < 1:
        raise ValueError("A valid slot numbering format is required.")

    slot_numbers = [
        f"{prefix}{number:0{number_width}d}"
        for number in range(start_number, end_number + 1)
    ]

    records = [
        (
            area_id,
            slot_number,
            vehicle_type,
            slot_status
        )
        for slot_number in slot_numbers
    ]

    try:
        with db:
            db.executemany("""
                INSERT INTO parking_slots (
                    area_id,
                    slot_number,
                    supported_vehicle_type,
                    slot_status
                )
                VALUES (?, ?, ?, ?)
            """, records)

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "One or more slot numbers already exist in this parking area, "
            "or the selected parking area is invalid. "
            "No slots were created."
        ) from error

    return slot_numbers
