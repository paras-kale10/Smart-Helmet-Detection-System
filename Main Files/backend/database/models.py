import sqlite3
import os
from config import DB_PATH

def get_db():
    """Get a database connection."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database schema."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS violations (
            violation_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number VARCHAR(20),
            date           DATE,
            time           TIME,
            location       VARCHAR(100),
            image_path     VARCHAR(255),
            violation_type VARCHAR(50),
            confidence     REAL,
            is_repeat      INTEGER DEFAULT 0,
            rider_count    INTEGER DEFAULT 1,
            created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def insert_violation(vehicle_number, date, time, location, image_path,
                     violation_type, confidence, is_repeat=0, rider_count=1):
    """Insert a new violation record."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO violations
            (vehicle_number, date, time, location, image_path, violation_type,
             confidence, is_repeat, rider_count)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (vehicle_number, date, time, location, image_path, violation_type,
          confidence, int(is_repeat), rider_count))
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id

def get_all_violations(page=1, per_page=20, search=None):
    """Get paginated violations."""
    conn = get_db()
    cursor = conn.cursor()
    offset = (page - 1) * per_page
    if search:
        like = f"%{search}%"
        cursor.execute("""
            SELECT * FROM violations
            WHERE vehicle_number LIKE ? OR location LIKE ? OR violation_type LIKE ?
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        """, (like, like, like, per_page, offset))
        cursor2 = conn.cursor()
        cursor2.execute("""
            SELECT COUNT(*) FROM violations
            WHERE vehicle_number LIKE ? OR location LIKE ? OR violation_type LIKE ?
        """, (like, like, like))
    else:
        cursor.execute("""
            SELECT * FROM violations ORDER BY created_at DESC LIMIT ? OFFSET ?
        """, (per_page, offset))
        cursor2 = conn.cursor()
        cursor2.execute("SELECT COUNT(*) FROM violations")

    rows = [dict(r) for r in cursor.fetchall()]
    total = cursor2.fetchone()[0]
    conn.close()
    return rows, total

def get_violation_by_id(vid):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM violations WHERE violation_id = ?", (vid,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def delete_violation(vid):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM violations WHERE violation_id = ?", (vid,))
    conn.commit()
    conn.close()

def get_stats():
    """Get summary statistics."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM violations")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM violations WHERE date = date('now')")
    today = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(DISTINCT vehicle_number) FROM violations
        WHERE vehicle_number IN (
            SELECT vehicle_number FROM violations
            GROUP BY vehicle_number HAVING COUNT(*) >= 3
        )
    """)
    repeat_offenders = cursor.fetchone()[0]

    cursor.execute("""
        SELECT strftime('%H', time) as hour, COUNT(*) as cnt
        FROM violations
        GROUP BY hour
        ORDER BY cnt DESC
        LIMIT 1
    """)
    peak_row = cursor.fetchone()
    peak_hour = f"{peak_row[0]}:00" if peak_row else "N/A"

    # Hourly breakdown
    cursor.execute("""
        SELECT strftime('%H', time) as hour, COUNT(*) as cnt
        FROM violations
        GROUP BY hour
        ORDER BY hour
    """)
    hourly = [{"hour": r[0], "count": r[1]} for r in cursor.fetchall()]

    # Violation type breakdown
    cursor.execute("""
        SELECT violation_type, COUNT(*) as cnt
        FROM violations
        GROUP BY violation_type
    """)
    by_type = [{"type": r[0], "count": r[1]} for r in cursor.fetchall()]

    conn.close()
    return {
        "total": total,
        "today": today,
        "repeat_offenders": repeat_offenders,
        "peak_hour": peak_hour,
        "hourly": hourly,
        "by_type": by_type,
    }

def count_violations_by_plate(plate):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM violations WHERE vehicle_number = ?", (plate,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_latest_violations(n=10):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM violations ORDER BY created_at DESC LIMIT ?
    """, (n,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows
