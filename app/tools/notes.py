from app.core.database import get_connection


def save_note(title: str, content: str) -> str:
    """
    Save a note in the AgentForge database.
    """

    with get_connection() as connection:

        # connection.execute("""
        #     CREATE TABLE IF NOT EXISTS notes (
        #         id INTEGER PRIMARY KEY AUTOINCREMENT,
        #         title TEXT NOT NULL,
        #         content TEXT NOT NULL,
        #         created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        #     )
        # """)

        cursor = connection.execute(
            """
            INSERT INTO notes (title, content)
            VALUES (?, ?)
            """,
            (title, content),
        )

        note_id = cursor.lastrowid

    return f"Note saved successfully. Note ID: {note_id}"


def fetch_all_notes() -> list[dict]:
    """Fetch all saved notes from the database, newest first."""

    with get_connection() as connection:
        # connection.execute("""
        #     CREATE TABLE IF NOT EXISTS notes (
        #         id INTEGER PRIMARY KEY AUTOINCREMENT,
        #         title TEXT NOT NULL,
        #         content TEXT NOT NULL,
        #         created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        #     )
        # """)

        rows = connection.execute("""
            SELECT id, title, content, created_at
            FROM notes
            ORDER BY created_at DESC, id DESC
        """).fetchall()

    return [dict(row) for row in rows]


def get_notes() -> list[dict]:
    """Alias for fetch_all_notes()."""
    return fetch_all_notes()
