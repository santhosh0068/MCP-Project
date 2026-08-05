import sqlite3
from datetime import date, datetime
from contextlib import contextmanager

DB_PATH = "applications.db"

VALID_STATUSES = ["applied", "screening", "interview_scheduled", "interviewed",
                   "offer", "rejected", "withdrawn"]


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # lets us access columns by name, not just index
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'applied',
                date_applied TEXT NOT NULL,
                last_updated TEXT NOT NULL,
                notes TEXT DEFAULT ''
            )
        """)


def add_application(company: str, role: str, notes: str = "") -> dict:
    today = date.today().isoformat()
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO applications (company, role, status, date_applied, last_updated, notes) "
            "VALUES (?, ?, 'applied', ?, ?, ?)",
            (company, role, today, today, notes)
        )
        new_id = cursor.lastrowid
    return {"id": new_id, "company": company, "role": role, "status": "applied", "date_applied": today}


def update_status(application_id: int, new_status: str) -> dict:
    if new_status not in VALID_STATUSES:
        return {"error": f"Invalid status '{new_status}'. Must be one of: {VALID_STATUSES}"}

    now = date.today().isoformat()
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE applications SET status = ?, last_updated = ? WHERE id = ?",
            (new_status, now, application_id)
        )
        if cursor.rowcount == 0:
            return {"error": f"No application found with id {application_id}"}

    return get_application(application_id)


def get_application(application_id: int) -> dict:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM applications WHERE id = ?", (application_id,)).fetchone()
    if row is None:
        return {"error": f"No application found with id {application_id}"}
    return dict(row)


def list_applications(status_filter: str = None) -> list:
    with get_connection() as conn:
        if status_filter:
            rows = conn.execute(
                "SELECT * FROM applications WHERE status = ? ORDER BY last_updated DESC",
                (status_filter,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM applications ORDER BY last_updated DESC").fetchall()
    return [dict(row) for row in rows]


def get_stats() -> dict:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) as count FROM applications GROUP BY status"
        ).fetchall()
    stats = {row["status"]: row["count"] for row in rows}
    stats["total"] = sum(stats.values())
    return stats


def delete_application(application_id: int) -> dict:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM applications WHERE id = ?", (application_id,))
    if cursor.rowcount == 0:
        return {"error": f"No application found with id {application_id}"}
    return {"deleted": application_id}


# ============================================================
# Self-test -- proves this is genuinely stateful, unlike RAG over static text
# ============================================================
if __name__ == "__main__":
    import os
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)   # fresh start for the test

    init_db()

    print("=== Adding applications ===")
    app1 = add_application("Cognizant", "AI/ML Associate", "Applied via referral")
    app2 = add_application("Accenture", "AI/ML Computational Science Associate")
    print(app1)
    print(app2)

    print("\n=== Updating status (THIS is the action RAG can't do) ===")
    updated = update_status(app1["id"], "interview_scheduled")
    print(updated)

    print("\n=== List all applications ===")
    for app in list_applications():
        print(app)

    print("\n=== Filter by status ===")
    print(list_applications(status_filter="applied"))

    print("\n=== Stats ===")
    print(get_stats())

    print("\n=== Invalid status (should error cleanly) ===")
    print(update_status(app2["id"], "not_a_real_status"))
