import os
import sqlite3
from typing import Dict, Any

BASE_DIR = r"C:/Users/Praveen Saxena/Desktop/hr-it-helpdesk-agent"
DB_PATH = os.path.join(BASE_DIR, "helpdesk.db")
DB_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")

def get_db_connection():
    if DB_URL.startswith("sqlite"):
        # extract path after sqlite:///
        path_part = DB_URL.replace("sqlite:///", "")
        if not os.path.isabs(path_part):
            path_part = os.path.join(BASE_DIR, path_part)
        conn = sqlite3.connect(path_part)
        conn.row_factory = sqlite3.Row
        return conn
    else:
        import psycopg2
        import psycopg2.extras
        return psycopg2.connect(DB_URL, cursor_factory=psycopg2.extras.RealDictCursor)

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    if DB_URL.startswith("sqlite"):
        cursor.executescript("""
        CREATE TABLE IF NOT EXISTS employees (
            employee_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            email TEXT NOT NULL,
            pto_remaining REAL NOT NULL,
            sick_leave_remaining INTEGER NOT NULL,
            equipment_assigned TEXT
        );

        CREATE TABLE IF NOT EXISTS helpdesk_tickets (
            ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT DEFAULT 'Open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (employee_id) REFERENCES employees (employee_id)
        );
        """)
        cursor.execute("SELECT COUNT(*) FROM employees WHERE employee_id = 'E102'")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO employees VALUES ('E101', 'Alice Smith', 'Engineering', 'alice.smith@company.com', 14.5, 8, 'MacBook Pro 16 Inch')")
            cursor.execute("INSERT INTO employees VALUES ('E102', 'Bob Jones', 'Human Resources', 'bob.jones@company.com', 18.0, 10, 'Dell Latitude 5540')")
            cursor.execute("INSERT INTO employees VALUES ('E103', 'Charlie Brown', 'Finance', 'charlie.brown@company.com', 5.5, 3, 'MacBook Pro 14 Inch')")
    conn.commit()
    conn.close()

class MCPServerClient:
    def __init__(self):
        init_db()

    def get_employee_info(self, employee_id: str) -> Dict[str, Any]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,))
        row = cursor.fetchone()
        conn.close()
        if not row:
            return {"error": f"Employee {employee_id} not found."}
        return dict(row)

    def create_ticket(self, employee_id: str, category: str, description: str) -> Dict[str, Any]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO helpdesk_tickets (employee_id, category, description) VALUES (?, ?, ?)", (employee_id, category, description))
        conn.commit()
        ticket_id = cursor.lastrowid
        conn.close()
        return {
            "success": True,
            "ticket_id": ticket_id,
            "message": f"Support ticket #{ticket_id} created successfully for {employee_id}."
        }
