
-- ==========================================================
-- SMART PARKING MANAGEMENT SYSTEM
-- Database Schema
-- Database: SQLite
-- ==========================================================

PRAGMA foreign_keys = ON;

-- 1. USERS TABLE
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'OPERATOR'
        CHECK (role IN ('ADMIN', 'OPERATOR')),
    is_active INTEGER NOT NULL DEFAULT 1
        CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 2. PARKING AREAS TABLE
CREATE TABLE IF NOT EXISTS parking_areas (
    area_id INTEGER PRIMARY KEY AUTOINCREMENT,
    area_name TEXT NOT NULL UNIQUE,
    description TEXT,
    hourly_rate REAL NOT NULL CHECK (hourly_rate >= 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 3. PARKING SLOTS TABLE
CREATE TABLE IF NOT EXISTS parking_slots (
    slot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    area_id INTEGER NOT NULL,
    slot_number TEXT NOT NULL,
    supported_vehicle_type TEXT NOT NULL
        CHECK (
            supported_vehicle_type IN
            ('CAR', 'BIKE', 'EV', 'ANY')
        ),
    slot_status TEXT NOT NULL DEFAULT 'ACTIVE'
        CHECK (slot_status IN ('ACTIVE', 'MAINTENANCE')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (area_id, slot_number),

    FOREIGN KEY (area_id)
        REFERENCES parking_areas(area_id)
        ON DELETE RESTRICT
);

-- 4. VEHICLES TABLE
CREATE TABLE IF NOT EXISTS vehicles (
    vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
    registration_number TEXT NOT NULL UNIQUE,
    owner_name TEXT NOT NULL,
    phone_number TEXT,
    vehicle_type TEXT NOT NULL
        CHECK (vehicle_type IN ('CAR', 'BIKE', 'EV')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 5. PARKING SESSIONS TABLE
CREATE TABLE IF NOT EXISTS parking_sessions (
    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER NOT NULL,
    slot_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,

    entry_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    exit_time TEXT,

    total_amount REAL CHECK (
        total_amount IS NULL OR total_amount >= 0
    ),

    session_status TEXT NOT NULL DEFAULT 'ACTIVE'
        CHECK (
            session_status IN ('ACTIVE', 'COMPLETED')
        ),

    CHECK (
        (session_status = 'ACTIVE' AND exit_time IS NULL)
        OR
        (session_status = 'COMPLETED' AND exit_time IS NOT NULL)
    ),

    FOREIGN KEY (vehicle_id)
        REFERENCES vehicles(vehicle_id),

    FOREIGN KEY (slot_id)
        REFERENCES parking_slots(slot_id),

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
);

-- Prevent two active vehicles from using the same slot.
CREATE UNIQUE INDEX IF NOT EXISTS
idx_unique_active_slot
ON parking_sessions(slot_id)
WHERE session_status = 'ACTIVE';

-- Prevent the same vehicle from having multiple active sessions.
CREATE UNIQUE INDEX IF NOT EXISTS
idx_unique_active_vehicle
ON parking_sessions(vehicle_id)
WHERE session_status = 'ACTIVE';

-- 6. PAYMENTS TABLE
CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL UNIQUE,

    amount REAL NOT NULL CHECK (amount >= 0),

    payment_method TEXT NOT NULL
        CHECK (
            payment_method IN ('CASH', 'UPI', 'CARD', 'ONLINE')
        ),

    payment_status TEXT NOT NULL DEFAULT 'PENDING'
        CHECK (
            payment_status IN
            ('PENDING', 'PAID', 'FAILED', 'REFUNDED')
        ),

    payment_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (session_id)
        REFERENCES parking_sessions(session_id)
);

-- ==========================================================
-- PERFORMANCE INDEXES
-- ==========================================================

CREATE INDEX IF NOT EXISTS idx_vehicle_registration
ON vehicles(registration_number);

CREATE INDEX IF NOT EXISTS idx_session_entry_time
ON parking_sessions(entry_time);

CREATE INDEX IF NOT EXISTS idx_session_status
ON parking_sessions(session_status);

CREATE INDEX IF NOT EXISTS idx_payment_status
ON payments(payment_status);
