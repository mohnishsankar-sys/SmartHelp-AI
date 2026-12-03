import sqlite3
from datetime import datetime, timezone
from .config import DATABASE_PATH

def connect():
    con = sqlite3.connect(DATABASE_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_code TEXT UNIQUE NOT NULL,
            student_name TEXT,
            student_email TEXT,
            conversation TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            department TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL
        )''')

def create_ticket(data):
    now = datetime.now(timezone.utc).isoformat()
    with connect() as con:
        cur = con.execute('''INSERT INTO tickets
        (ticket_code, student_name, student_email, conversation, category, priority, department, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Open', ?)''',
        (data["ticket_code"], data.get("student_name",""), data.get("student_email",""),
         data["conversation"], data["category"], data["priority"], data["department"], now))
        return cur.lastrowid

def list_tickets():
    with connect() as con:
        rows = con.execute("SELECT * FROM tickets ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]

def update_ticket(ticket_id, status):
    with connect() as con:
        con.execute("UPDATE tickets SET status=? WHERE id=?", (status, ticket_id))
