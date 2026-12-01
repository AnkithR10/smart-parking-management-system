
from app.database.db import get_db


def get_dashboard_stats():
    db = get_db()

    # Total registered parking slots
    total_slots = db.execute("""
        SELECT COUNT(*) AS total
        FROM parking_slots
    """).fetchone()["total"]

    # Available active slots (not occupied by an active session)
    available_slots = db.execute("""
        SELECT COUNT(*) AS total
        FROM parking_slots AS ps
        WHERE ps.slot_status = 'ACTIVE'
        AND NOT EXISTS (
            SELECT 1
            FROM parking_sessions AS sess
            WHERE sess.slot_id = ps.slot_id
            AND sess.session_status = 'ACTIVE'
        )
    """).fetchone()["total"]

    # Currently occupied slots
    occupied_slots = db.execute("""
        SELECT COUNT(DISTINCT slot_id) AS total
        FROM parking_sessions
        WHERE session_status = 'ACTIVE'
    """).fetchone()["total"]

    # Currently active parking sessions
    active_sessions = db.execute("""
        SELECT COUNT(*) AS total
        FROM parking_sessions
        WHERE session_status = 'ACTIVE'
    """).fetchone()["total"]

    return {
        "total_slots": total_slots,
        "available_slots": available_slots,
        "occupied_slots": occupied_slots,
        "active_sessions": active_sessions
    }
