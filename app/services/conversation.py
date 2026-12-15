import json

from sqlalchemy import delete, func, insert, select, update

from app.core.database import get_connection
from app.core.db import get_session
from app.core.models.converstions import Conversation
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.models.messages import Message


class ConversationManager:
    """
    Manage persistent conversation histories using SQLite.
    """

    def create_conversation(self, session_id: str):
        # with get_connection() as connection:

        #     connection.execute(
        #         """
        #         INSERT OR IGNORE INTO conversations (session_id)
        #         VALUES (?)
        #         """,
        #         (session_id,),
        #     )
        with get_session() as session:
            session.execute(
                pg_insert(Conversation)
                .values(session_id=session_id)
                .on_conflict_do_nothing(index_elements=["session_id"])
            )

    def get_or_create(self, session_id: str) -> list:
        """
        Retrieve conversation history from SQLite.
        Create a conversation if it doesn't exist.
        """

        self.create_conversation(session_id)

        # with get_connection() as connection:

        #     rows = connection.execute(
        #         """
        #         SELECT role, content, tool_calls,
        #                tool_call_id, name
        #         FROM messages
        #         WHERE session_id = ?
        #         ORDER BY id ASC
        #         """,
        #         (session_id,),
        #     ).fetchall()
        with get_session() as session:
            rows = session.scalars(
                select(Message)
                .where(Message.session_id == session_id)
                .order_by(Message.id)
            ).all()

        messages = [
            {
                "role": "system",
                "content": (
                    "You are AgentWick, a helpful AI agent. "
                    "Use available tools whenever necessary. "
                    "Never claim a tool was executed unless "
                    "you received its result. Explain tool "
                    "failures honestly."
                ),
            }
        ]

        for row in rows or ():

            message = {
                "role": row["role"],
                "content": row["content"],
            }

            if row["tool_calls"]:
                message["tool_calls"] = row.tool_calls
                # json.loads(row["tool_calls"])

            if row["tool_call_id"]:
                message["tool_call_id"] = row.tool_call_id
                # row["tool_call_id"]

            if row["name"]:
                message["name"] = row.name
                # row["name"]

            messages.append(message)

        return messages

    def save_message(self, session_id: str, message: dict):
        """
        Save an individual message to SQLite.
        """

        self.create_conversation(session_id)

        tool_calls = message.get("tool_calls")

        if tool_calls is not None:
            tool_calls = json.dumps(tool_calls)

        with get_session() as session:

            # connection.execute(
            #     """
            #     INSERT INTO messages (
            #         session_id,
            #         role,
            #         content,
            #         tool_calls,
            #         tool_call_id,
            #         name
            #     )
            #     VALUES (?, ?, ?, ?, ?, ?)
            #     """,
            #     (
            #         session_id,
            #         message.get("role"),
            #         message.get("content"),
            #         tool_calls,
            #         message.get("tool_call_id"),
            #         message.get("name"),
            #     ),
            # )

            # connection.execute(
            #     """
            #     UPDATE conversations
            #     SET updated_at = CURRENT_TIMESTAMP
            #     WHERE session_id = ?
            #     """,
            #     (session_id,),
            # )
            session.execute(
                insert(Message).values({**message, "session_id": session_id})
            )
            session.execute(
                update(Conversation)
                .where(Conversation.session_id == session_id)
                .values(updated_at=func.now())
            )

    def clear(self, session_id: str):
        """
        Delete a conversation and its messages.
        """

        with get_session() as session:

            # connection.execute(
            #     "DELETE FROM messages WHERE session_id = ?", (session_id,)
            # )

            # connection.execute(
            #     "DELETE FROM conversations WHERE session_id = ?", (session_id,)
            # )
            session.execute(delete(Message).where(Message.session_id == session_id))
            session.execute(
                delete(Conversation).where(Message.session_id == session_id)
            )
