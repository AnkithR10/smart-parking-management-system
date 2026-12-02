<div align="center">

# ParkSmart

### Smart Parking Management System

A database-driven web application for organising parking areas, parking slots, vehicle records, parking sessions, and payment information.

![Python](https://img.shields.io/badge/Python-Backend-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-black?logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite)
![Project](https://img.shields.io/badge/Project-Academic%20Prototype-3B82F6)

</div>

---

## Overview

ParkSmart is a web-based parking management application developed with **Python, Flask, and SQLite**. It provides a central place to maintain parking facilities, individual parking spaces, registered vehicles, parking sessions, and payment records.

The project places particular emphasis on relational database design and SQL operations. The six main tables are connected through primary-key and foreign-key relationships, allowing the application to retrieve related information without unnecessarily duplicating records.

## Problem Statement

Traditional parking operations often rely on manual processes to record vehicle entries and exits, monitor slot availability, maintain vehicle details, calculate charges, and track payments. These processes can lead to inconsistent records, duplicate entries, inefficient slot allocation, and difficulty retrieving historical information.

ParkSmart addresses this by providing a structured relational database and a web interface for carrying out common parking-management operations.

## Implemented Features

- **Dashboard:** Displays high-level parking information and recent activity based on the available database records.
- **Parking Area Management:** Add and view parking areas, descriptions, and hourly rates.
- **Parking Slot Management:** Manage individual spaces, associate slots with parking areas, and generate slots in bulk with validation.
- **Vehicle Management:** Register, search, edit, and delete eligible vehicle records. Vehicle types include CAR, BIKE, and EV.
- **Parking Session Management:** Record vehicle entry and exit, assign compatible available slots, maintain timestamps and session status, and calculate parking charges.
- **Payment Management:** Store payment records associated with parking sessions, view payment details, search and filter records, and manually confirm pending payments.

> **Scope note:** Reports & Analytics and Settings appear in the navigation shown in some screenshots, but they are not presented here as completed modules. They remain outside the implemented project scope.

## Application Screenshots

The screenshots below are from the supplied ParkSmart application captures. Vehicle-related sample details have been blurred or redacted before inclusion in this public-facing README.

### Dashboard

<p align="center">
  <img src="assets/screenshots/dashboard-overview.webp" alt="ParkSmart dashboard overview" width="92%">
</p>

The dashboard screenshot was captured before parking sessions were recorded; the summary values are populated from the database as operational records are added.

### Parking Areas and Slots

<table>
  <tr>
    <td width="50%" align="center">
      <img src="assets/screenshots/parking-areas.webp" alt="Parking areas list" width="100%"><br>
      <strong>Parking Areas</strong>
    </td>
    <td width="50%" align="center">
      <img src="assets/screenshots/parking-slots.webp" alt="Parking slots list" width="100%"><br>
      <strong>Parking Slots</strong>
    </td>
  </tr>
</table>

### Vehicle Management

<table>
  <tr>
    <td width="50%" align="center">
      <img src="assets/screenshots/vehicle-management.webp" alt="Vehicle management list with sample details redacted" width="100%"><br>
      <strong>Vehicle List and Search</strong>
    </td>
    <td width="50%" align="center">
      <img src="assets/screenshots/vehicle-edit-form.webp" alt="Vehicle edit form with sample details redacted" width="100%"><br>
      <strong>Edit Vehicle Details</strong>
    </td>
  </tr>
</table>

### Slot Validation

<p align="center">
  <img src="assets/screenshots/bulk-slot-validation.webp" alt="Bulk parking slot creation form showing duplicate-slot validation feedback" width="92%">
</p>

The bulk-slot screenshot shows validation feedback when the selected parking area or requested slot range fails validation. The operation is rejected rather than creating invalid or duplicate slot records.

## Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Backend | Python | Application logic |
| Web framework | Flask | Routes, request handling, and application structure |
| Database | SQLite | Persistent relational data storage |
| Database interface | Python `sqlite3` | Connect to SQLite and execute SQL statements |
| Frontend | HTML, CSS, Jinja templates | Render application pages and forms |

SQLite stores the application data in `instance/parking.db`. The database connection helper is maintained in `app/database/db.py`.

## Relational Database Design

ParkSmart uses six main tables:

| Table | Purpose | Key relationship |
|---|---|---|
| `users` | Stores application user/operator records | Referenced by `parking_sessions` |
| `parking_areas` | Stores parking-area information and hourly rates | One area can contain multiple slots |
| `parking_slots` | Stores individual parking spaces | References `parking_areas`; referenced by sessions |
| `vehicles` | Stores registered vehicle details | One vehicle can have multiple sessions over time |
| `parking_sessions` | Stores vehicle entry, exit, amount, and session status | References vehicles, slots, and users |
| `payments` | Stores payment amount, method, status, and date | References the related parking session through `session_id` |

### Table Relationships

```mermaid
flowchart LR
    A[parking_areas] -->|area_id| S[parking_slots]
    V[vehicles] -->|vehicle_id| PS[parking_sessions]
    S -->|slot_id| PS
    U[users] -->|user_id| PS
    PS -->|session_id| P[payments]
```

- `parking_areas.area_id` is referenced by `parking_slots.area_id`.
- `parking_sessions` contains references to the vehicle, slot, and operator associated with a session.
- `payments.session_id` links a payment record to its parking session.
- A parking slot may be used by multiple sessions over time, while the application checks active sessions before allocating it again.

### SQL Concepts Used

- **Primary keys** to uniquely identify records.
- **Foreign keys** to maintain relationships between tables.
- **INSERT** to create vehicle, slot, session, and payment records.
- **SELECT** with **WHERE**, **ORDER BY**, and **LIKE** for retrieval, filtering, searching, and sorting.
- **UPDATE** to modify vehicle details, complete parking sessions, and update payment status.
- **DELETE** for permitted record removal, subject to application rules.
- **JOIN** to retrieve session information together with related vehicle, slot, area, operator, and payment information.
- **Aggregate functions** such as `COUNT` and `SUM` for dashboard and payment summaries.
- **Parameterised queries** to pass user-provided values separately from SQL statements.

## Core Parking Workflow

1. An operator creates a parking area and defines its hourly rate.
2. Individual parking slots are created and linked to that area.
3. A vehicle is registered in the `vehicles` table.
4. At entry, the application checks the vehicle and finds a compatible slot that is not associated with an active session.
5. A new record is inserted into `parking_sessions`, including the vehicle, slot, operator, entry time, and active status.
6. At exit, the session is updated with the exit time, calculated amount, and completed status.
7. A payment record is stored in `payments` and linked to the completed session.

### Parking Charge Calculation

The implemented billing logic rounds a started hour upward and applies a minimum one-hour charge:

\[
H = \max(1,\lceil\text{duration in hours}\rceil)
\]

\[
\text{Total Amount} = H \times \text{Hourly Rate}
\]

### Payment Status Handling

- Cash payments are marked as paid when collected.
- Digital payment methods remain pending until they are manually verified and confirmed in the application.
- The confirmation operation only allows a pending payment to transition to paid; already-paid records are not confirmed again.

**Note:** The project does not integrate a live payment gateway. Digital payment confirmation is manual.

## Project Structure

```text
smart-parking-management-system/
│
├── app/
│   ├── database/
│   │   └── db.py
│   ├── routes/
│   │   ├── vehicle.py
│   │   ├── payment.py
│   │   └── ...                 # Other application route modules
│   ├── services/
│   │   ├── vehicle_service.py
│   │   ├── payment_service.py
│   │   └── ...                 # Other module service files
│   ├── static/                 # CSS and static assets
│   ├── templates/
│   │   ├── payments/
│   │   │   ├── list.html
│   │   │   └── details.html
│   │   ├── parking_slots/
│   │   │   └── base.html
│   │   └── ...                 # Other module templates
│   ├── __init__.py
│   └── config.py
│
├── docs/
├── instance/
│   └── parking.db              # Local SQLite database
├── tests/
├── run.py
├── LICENSE
└── README.md
```

The `.venv/` virtual environment is created locally and should not be committed to the repository.

## Getting Started (Windows)

### 1. Open the project folder

```powershell
cd smart-parking-management-system
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Flask

```powershell
pip install Flask
```

Python includes the `sqlite3` module in its standard library, so a separate SQLite server is not required.

### 4. Run the application

```powershell
python run.py
```

Open the local application in a browser:

```text
http://127.0.0.1:5000/
```

The application uses the configured SQLite database under `instance/`. Preserve the database initialisation/configuration files when setting up a fresh copy of the project.

## Current Scope and Future Enhancements

The current implementation focuses on core parking administration and payment-record management. Possible future enhancements include:

- A completed Reports & Analytics module.
- A Settings module for application configuration.
- Integration with a verified online payment gateway.
- Automated number-plate recognition and sensor-based occupancy detection.
- Production deployment, stronger role-based access control, and operational monitoring.

These are future enhancements and are not claimed as completed features.

## Academic Project

ParkSmart was developed collaboratively as an academic project to apply relational database concepts and SQL operations in a practical web application.

Refer to the repository's `LICENSE` file for the applicable usage terms.
