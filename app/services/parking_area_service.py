
from app.database.db import get_db


def get_all_parking_areas():
    db = get_db()

    areas = db.execute("""
        SELECT
            pa.area_id,
            pa.area_name,
            pa.description,
            pa.hourly_rate,
            COUNT(ps.slot_id) AS total_slots,
            SUM(
                CASE
                    WHEN ps.slot_status = 'ACTIVE'
                    AND NOT EXISTS (
                        SELECT 1
                        FROM parking_sessions AS sess
                        WHERE sess.slot_id = ps.slot_id
                        AND sess.session_status = 'ACTIVE'
                    )
                    THEN 1
                    ELSE 0
                END
            ) AS available_slots
        FROM parking_areas AS pa
        LEFT JOIN parking_slots AS ps
            ON pa.area_id = ps.area_id
        GROUP BY
            pa.area_id,
            pa.area_name,
            pa.description,
            pa.hourly_rate
        ORDER BY pa.area_id DESC
    """).fetchall()

    return areas


def create_parking_area(area_name, description, hourly_rate):
    db = get_db()

    db.execute("""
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

    db.commit()
