
from app.core.database import get_connection


def save_note(title: str, content: str) -> str:
    """
    Save a note in the AgentForge database.
    """

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor = connection.execute(
            """
            INSERT INTO notes (title, content)
            VALUES (?, ?)
            """,
            (title, content)
        )

        note_id = cursor.lastrowid

    return f"Note saved successfully. Note ID: {note_id}"
