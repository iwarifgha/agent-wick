from sqlalchemy import desc, insert, select

from app.core.db import get_session
from app.core.models.notes import Note


def save_note(title: str, content: str) -> str:
    """
    Save a note in the AgentForge database.
    """

    with get_session() as session:

        # cursor = connection.execute(
        #     """
        #     INSERT INTO notes (title, content)
        #     VALUES (?, ?)
        #     """,
        #     (title, content),
        # )
        note_id = session.scalar(
            insert(Note).values(title=title, content=content).returning(Note.id)
        )

    return f"Note saved successfully. Note ID: {note_id}"


def fetch_all_notes() -> list[dict]:
    """Fetch all saved notes from the database, newest first."""

    # with get_connection() as connection:

    #     rows = connection.execute("""
    #         SELECT id, title, content, created_at
    #         FROM notes
    #         ORDER BY created_at DESC, id DESC
    #     """).fetchall()
    with get_session() as session:
        rows = (
            session.execute(
                select(Note.id, Note.title, Note.content, Note.created_at).order_by(
                    desc(Note.created_at), desc(Note.id)
                )
            )
            .mappings()
            .all()
        )
    return [dict(row) for row in rows]
