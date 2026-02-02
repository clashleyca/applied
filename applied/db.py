"""Database operations for job applications."""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

DATA_DIR = Path.home() / ".applied"
DB_PATH = DATA_DIR / "applications.db"


def get_connection() -> sqlite3.Connection:
    """Get a database connection, creating the database if needed."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initialize the database schema."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY,
            url TEXT NOT NULL,
            employer TEXT,
            title TEXT,
            summary TEXT,
            raw_content TEXT,
            resume_path TEXT,
            resume_name TEXT,
            cover_letter_path TEXT,
            cover_letter_name TEXT,
            status TEXT DEFAULT 'applied',
            applied_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_date DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Migrate existing tables
    try:
        conn.execute("ALTER TABLE applications ADD COLUMN resume_name TEXT")
    except sqlite3.OperationalError:
        pass
    try:
        conn.execute("ALTER TABLE applications ADD COLUMN cover_letter_name TEXT")
    except sqlite3.OperationalError:
        pass
    conn.commit()
    conn.close()


def add_application(
    url: str,
    employer: Optional[str] = None,
    title: Optional[str] = None,
    summary: Optional[str] = None,
    raw_content: Optional[str] = None,
    resume_path: Optional[str] = None,
    resume_name: Optional[str] = None,
    cover_letter_path: Optional[str] = None,
    cover_letter_name: Optional[str] = None,
) -> int:
    """Add a new application and return its ID."""
    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO applications
        (url, employer, title, summary, raw_content, resume_path, resume_name,
         cover_letter_path, cover_letter_name)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (url, employer, title, summary, raw_content, resume_path, resume_name,
         cover_letter_path, cover_letter_name),
    )
    app_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return app_id


def get_application(app_id: int) -> Optional[sqlite3.Row]:
    """Get a single application by ID."""
    conn = get_connection()
    cursor = conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (app_id,),
    )
    row = cursor.fetchone()
    conn.close()
    return row


def get_all_applications() -> list[sqlite3.Row]:
    """Get all applications."""
    conn = get_connection()
    cursor = conn.execute(
        "SELECT * FROM applications ORDER BY applied_date DESC"
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def update_status(app_id: int, status: str) -> bool:
    """Update an application's status. Returns True if found."""
    conn = get_connection()
    cursor = conn.execute(
        """
        UPDATE applications
        SET status = ?, updated_date = ?
        WHERE id = ?
        """,
        (status, datetime.now().isoformat(), app_id),
    )
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def update_application(
    app_id: int,
    employer: Optional[str] = None,
    title: Optional[str] = None,
    resume_path: Optional[str] = None,
    resume_name: Optional[str] = None,
    cover_letter_path: Optional[str] = None,
    cover_letter_name: Optional[str] = None,
    applied_date: Optional[str] = None,
) -> Optional[sqlite3.Row]:
    """Update application fields. Returns old row if found."""
    conn = get_connection()
    cursor = conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (app_id,),
    )
    old_row = cursor.fetchone()

    if not old_row:
        conn.close()
        return None

    updates = []
    params = []

    if employer is not None:
        updates.append("employer = ?")
        params.append(employer)

    if title is not None:
        updates.append("title = ?")
        params.append(title)

    if resume_path is not None:
        updates.append("resume_path = ?")
        params.append(resume_path)

    if resume_name is not None:
        updates.append("resume_name = ?")
        params.append(resume_name)

    if cover_letter_path is not None:
        updates.append("cover_letter_path = ?")
        params.append(cover_letter_path)

    if cover_letter_name is not None:
        updates.append("cover_letter_name = ?")
        params.append(cover_letter_name)

    if applied_date is not None:
        updates.append("applied_date = ?")
        params.append(applied_date)

    if updates:
        updates.append("updated_date = ?")
        params.append(datetime.now().isoformat())
        params.append(app_id)

        conn.execute(
            f"UPDATE applications SET {', '.join(updates)} WHERE id = ?",
            params,
        )
        conn.commit()

    conn.close()
    return old_row


def delete_application(app_id: int) -> Optional[sqlite3.Row]:
    """Delete an application. Returns the deleted row if found."""
    conn = get_connection()
    cursor = conn.execute(
        "SELECT * FROM applications WHERE id = ?",
        (app_id,),
    )
    row = cursor.fetchone()
    if row:
        conn.execute("DELETE FROM applications WHERE id = ?", (app_id,))
        conn.commit()
    conn.close()
    return row
