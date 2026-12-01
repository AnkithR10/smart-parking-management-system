
import sqlite3
from flask import current_app, g


def get_db():
    if "db" not in g:
        connection = sqlite3.connect(
            current_app.config["DATABASE_PATH"]
        )

        connection.row_factory = sqlite3.Row

        # Enable foreign-key enforcement
        connection.execute("PRAGMA foreign_keys = ON")

        g.db = connection

    return g.db


def close_db(error=None):
    connection = g.pop("db", None)

    if connection is not None:
        connection.close()


def init_app(app):
    app.teardown_appcontext(close_db)
