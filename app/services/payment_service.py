from app.database.db import get_db


ALLOWED_PAYMENT_METHODS = ("CASH", "UPI", "CARD", "ONLINE")
ALLOWED_PAYMENT_STATUSES = ("PAID", "PENDING")


def get_payment_summary():
    db = get_db()

    summary = db.execute("""
        SELECT
            COUNT(*) AS total_payments,
            COALESCE(SUM(
                CASE WHEN payment_status = 'PAID' THEN amount ELSE 0 END
            ), 0) AS total_collected,
            COALESCE(SUM(
                CASE WHEN payment_status = 'PENDING' THEN amount ELSE 0 END
            ), 0) AS pending_amount,
            COALESCE(SUM(
                CASE WHEN payment_status = 'PAID' THEN 1 ELSE 0 END
            ), 0) AS paid_count,
            COALESCE(SUM(
                CASE WHEN payment_status = 'PENDING' THEN 1 ELSE 0 END
            ), 0) AS pending_count
        FROM payments
    """).fetchone()

    return dict(summary)


def get_payments(search="", payment_status="", payment_method=""):
    db = get_db()

    conditions = []
    parameters = []

    search = str(search or "").strip()
    payment_status = str(payment_status or "").strip().upper()
    payment_method = str(payment_method or "").strip().upper()

    if search:
        search_pattern = f"%{search}%"
        conditions.append("""
            (
                CAST(p.payment_id AS TEXT) LIKE ?
                OR CAST(p.session_id AS TEXT) LIKE ?
                OR v.registration_number LIKE ?
                OR v.owner_name LIKE ?
            )
        """)
        parameters.extend([search_pattern] * 4)

    if payment_status in ALLOWED_PAYMENT_STATUSES:
        conditions.append("p.payment_status = ?")
        parameters.append(payment_status)
    else:
        payment_status = ""

    if payment_method in ALLOWED_PAYMENT_METHODS:
        conditions.append("p.payment_method = ?")
        parameters.append(payment_method)
    else:
        payment_method = ""

    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    payments = db.execute(f"""
        SELECT
            p.payment_id,
            p.session_id,
            p.amount,
            p.payment_method,
            p.payment_status,
            p.payment_date,
            v.registration_number,
            v.owner_name,
            v.vehicle_type,
            sess.entry_time,
            sess.exit_time
        FROM payments p
        INNER JOIN parking_sessions sess
            ON sess.session_id = p.session_id
        INNER JOIN vehicles v
            ON v.vehicle_id = sess.vehicle_id
        {where_clause}
        ORDER BY p.payment_date DESC, p.payment_id DESC
    """, parameters).fetchall()

    return payments


def get_payment_details(payment_id):
    db = get_db()

    try:
        payment_id = int(payment_id)
    except (TypeError, ValueError):
        return None

    return db.execute("""
        SELECT
            p.payment_id,
            p.session_id,
            p.amount,
            p.payment_method,
            p.payment_status,
            p.payment_date,
            sess.entry_time,
            sess.exit_time,
            sess.total_amount,
            sess.session_status,
            v.registration_number,
            v.owner_name,
            v.phone_number,
            v.vehicle_type,
            ps.slot_number,
            pa.area_name,
            pa.hourly_rate,
            u.full_name AS operator_name
        FROM payments p
        INNER JOIN parking_sessions sess
            ON sess.session_id = p.session_id
        INNER JOIN vehicles v
            ON v.vehicle_id = sess.vehicle_id
        INNER JOIN parking_slots ps
            ON ps.slot_id = sess.slot_id
        INNER JOIN parking_areas pa
            ON pa.area_id = ps.area_id
        INNER JOIN users u
            ON u.user_id = sess.user_id
        WHERE p.payment_id = ?
    """, (payment_id,)).fetchone()


def confirm_payment(payment_id):
    db = get_db()

    try:
        payment_id = int(payment_id)
    except (TypeError, ValueError):
        raise ValueError("Invalid payment record.")

    payment = db.execute("""
        SELECT payment_id, payment_status, payment_method
        FROM payments
        WHERE payment_id = ?
    """, (payment_id,)).fetchone()

    if payment is None:
        raise ValueError("Payment record not found.")

    if payment["payment_status"] == "PAID":
        raise ValueError("This payment has already been confirmed.")

    if payment["payment_status"] != "PENDING":
        raise ValueError("This payment cannot be confirmed from its current status.")

    try:
        with db:
            cursor = db.execute("""
                UPDATE payments
                SET payment_status = 'PAID'
                WHERE payment_id = ?
                  AND payment_status = 'PENDING'
            """, (payment_id,))

            if cursor.rowcount != 1:
                raise ValueError(
                    "This payment was updated by another user. Refresh and try again."
                )

    except ValueError:
        raise
    except Exception as error:
        raise ValueError(
            "Unable to confirm the payment. No changes were saved."
        ) from error

    return {
        "payment_id": payment_id,
        "payment_method": payment["payment_method"],
        "payment_status": "PAID"
    }
