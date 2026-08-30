"""
SQLite ma'lumotlar bazasi bilan ishlash.
Har bir foydalanuvchi uchun vazifalar (tasks) va eslatmalar (reminders) saqlanadi.
"""
import sqlite3
from datetime import datetime
from contextlib import contextmanager

DB_PATH = "assistant.db"


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                done INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                chat_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                remind_at TEXT NOT NULL,
                sent INTEGER DEFAULT 0
            )
        """)
        conn.commit()


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


# ---------- TASKS ----------

def add_task(user_id: int, title: str) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO tasks (user_id, title, created_at) VALUES (?, ?, ?)",
            (user_id, title, datetime.now().isoformat()),
        )
        conn.commit()
        return cur.lastrowid


def list_tasks(user_id: int, only_pending: bool = True):
    with get_conn() as conn:
        query = "SELECT * FROM tasks WHERE user_id = ?"
        if only_pending:
            query += " AND done = 0"
        query += " ORDER BY id"
        rows = conn.execute(query, (user_id,)).fetchall()
        return [dict(r) for r in rows]


def complete_task(user_id: int, task_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE tasks SET done = 1 WHERE id = ? AND user_id = ?",
            (task_id, user_id),
        )
        conn.commit()
        return cur.rowcount > 0


def delete_task(user_id: int, task_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id),
        )
        conn.commit()
        return cur.rowcount > 0


# ---------- REMINDERS ----------

def add_reminder(user_id: int, chat_id: int, text: str, remind_at: str) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO reminders (user_id, chat_id, text, remind_at) VALUES (?, ?, ?, ?)",
            (user_id, chat_id, text, remind_at),
        )
        conn.commit()
        return cur.lastrowid


def get_due_reminders(now_iso: str):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM reminders WHERE sent = 0 AND remind_at <= ?",
            (now_iso,),
        ).fetchall()
        return [dict(r) for r in rows]


def mark_reminder_sent(reminder_id: int):
    with get_conn() as conn:
        conn.execute("UPDATE reminders SET sent = 1 WHERE id = ?", (reminder_id,))
        conn.commit()


def list_reminders(user_id: int):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM reminders WHERE user_id = ? AND sent = 0 ORDER BY remind_at",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]
