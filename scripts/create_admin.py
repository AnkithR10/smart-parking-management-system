
import sys
from pathlib import Path
from getpass import getpass

# Add the project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from werkzeug.security import generate_password_hash

from app import create_app
from app.database.db import get_db


def create_admin():
    app = create_app()

    with app.app_context():
        db = get_db()

        print("=" * 50)
        print("PARKSMART - INITIAL ADMINISTRATOR SETUP")
        print("=" * 50)

        full_name = input("Administrator full name: ").strip()
        username = input("Username: ").strip()

        if not full_name or not username:
            print("Error: Name and username are required.")
            return

        existing_user = db.execute(
            "SELECT user_id FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        if existing_user:
            print("Error: This username already exists.")
            return

        password = getpass("Create password: ")
        confirm_password = getpass("Confirm password: ")

        if len(password) < 8:
            print("Error: Password must contain at least 8 characters.")
            return

        if password != confirm_password:
            print("Error: Passwords do not match.")
            return

        password_hash = generate_password_hash(password)

        try:
            with db:
                db.execute(
                    """
                    INSERT INTO users (
                        full_name,
                        username,
                        password_hash,
                        role,
                        is_active
                    )
                    VALUES (?, ?, ?, 'ADMIN', 1)
                    """,
                    (full_name, username, password_hash)
                )

            print("\nAdministrator created successfully!")

        except Exception as error:
            print(f"\nAdministrator creation failed: {error}")
            raise


if __name__ == "__main__":
    create_admin()
