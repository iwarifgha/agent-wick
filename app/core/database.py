
# import sqlite3
# from pathlib import Path


# DATABASE_PATH = Path(__file__).resolve().parents[2] / "agentwick.db"


# # def get_connection():
# #     """
# #     Create a connection to the SQLite database.
# #     """

# #     connection = sqlite3.connect(DATABASE_PATH)

# #     # Return rows as dictionary-like objects.
# #     connection.row_factory = sqlite3.Row

# #     return connection
# # what are python decorators?
# # how is the get connection not closing the db connection before it is used?
# # the conversation get method could be better. it loops over an empty list

# from contextlib import contextmanager
# import sqlite3

# @contextmanager
# def get_connection():
#     connection = sqlite3.connect(DATABASE_PATH)
#     connection.row_factory = sqlite3.Row
#     connection.execute("PRAGMA foreign_keys = ON")

#     try:
#         yield connection
#         connection.commit()
#     except Exception:
#         connection.rollback()
#         raise
#     finally:
#         connection.close()


# def initialize_database():
#     """
#     Create the required database tables.
#     """

#     with get_connection() as connection:

#         connection.execute("""
#             CREATE TABLE IF NOT EXISTS conversations (
#                 session_id TEXT PRIMARY KEY,
#                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#                 updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#             )
#         """)

#         connection.execute("""
#             CREATE TABLE IF NOT EXISTS messages (
#                 id INTEGER PRIMARY KEY AUTOINCREMENT,
#                 session_id TEXT NOT NULL,
#                 role TEXT NOT NULL,
#                 content TEXT,
#                 tool_calls TEXT,
#                 tool_call_id TEXT,
#                 name TEXT,
#                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

#                 FOREIGN KEY (session_id)
#                 REFERENCES conversations(session_id)
#                 ON DELETE CASCADE
#             )
#         """)

#         connection.execute("""
#             CREATE TABLE IF NOT EXISTS notes (
#                 id INTEGER PRIMARY KEY AUTOINCREMENT,
#                 title TEXT NOT NULL,
#                 content TEXT NOT NULL,
#                 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#             )
#         """)

#         connection.commit()
