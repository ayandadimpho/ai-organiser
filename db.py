import sqlite3
from datetime import datetime

DB_PATH = "organiser.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            summary TEXT,
            created_at TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note_id INTEGER NOT NULL,
            task TEXT NOT NULL,
            owner TEXT,
            due_date TEXT,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'todo',
            FOREIGN KEY (note_id) REFERENCES notes(id))""")


def save_note(text, result):
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO notes (text, summary, created_at) VALUES (?, ?, ?)",
            (text, result.summary, datetime.now().isoformat()),
        )
        note_id = cur.lastrowid
        for item in result.action_items:
            dup = conn.execute(
                "SELECT 1 FROM tasks WHERE lower(task) = lower(?)"
                " AND COALESCE(due_date, '') = COALESCE(?, '')",
                (item.task, item.due_date),
            ).fetchone()
            if dup:
                continue
            conn.execute(
                "INSERT INTO tasks (note_id, task, owner, due_date, priority)"
                " VALUES (?, ?, ?, ?, ?)",
                (note_id, item.task, item.owner, item.due_date, item.priority),
            )
    return note_id


def get_tasks(status=None):
    query = "SELECT * FROM tasks"
    params = ()
    if status:
        query += " WHERE status = ?"
        params = (status,)
    query += " ORDER BY due_date IS NULL, due_date"
    with connect() as conn:
        return [dict(r) for r in conn.execute(query, params)]


def set_status(task_id, status):
    with connect() as conn:
        conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
