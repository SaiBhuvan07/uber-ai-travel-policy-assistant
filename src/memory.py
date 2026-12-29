import sqlite3
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "travel_assistant.db"


class ConversationMemory:

    def __init__(self):
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.create_table()

    def get_connection(self):
        return sqlite3.connect(DB_PATH)

    def create_table(self):
        with self.get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS conversation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def save_message(self, session_id, role, message):
        with self.get_connection() as conn:
            conn.execute("""
                INSERT INTO conversation_history
                (session_id, role, message, created_at)
                VALUES (?, ?, ?, ?)
            """, (
                session_id,
                role,
                message,
                datetime.now(timezone.utc).isoformat()
            ))

    def get_history(self, session_id, limit=10):
        with self.get_connection() as conn:
            rows = conn.execute("""
                SELECT role, message
                FROM conversation_history
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
            """, (session_id, limit)).fetchall()

        return [
            {"role": role, "message": message}
            for role, message in reversed(rows)
        ]

    def clear_history(self, session_id):
        with self.get_connection() as conn:
            conn.execute("""
                DELETE FROM conversation_history
                WHERE session_id = ?
            """, (session_id,))
