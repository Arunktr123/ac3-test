"""
User model — no access control enforcement.
AC-3 violation: no permission model, no role enforcement at data layer.
"""
import sqlite3
import hashlib
import os

DB = "users.db"


def init_db():
    """Initialize database with test data."""
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT,
            phone TEXT,
            role TEXT DEFAULT 'user',
            password TEXT NOT NULL,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT,
            user_id INTEGER,
            ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Insert test data
    try:
        conn.execute(
            "INSERT INTO users (username, email, role, password) VALUES (?, ?, ?, ?)",
            ("admin", "admin@company.com", "admin", "admin123")   # plaintext password
        )
        conn.execute(
            "INSERT INTO users (username, email, role, password) VALUES (?, ?, ?, ?)",
            ("alice", "alice@company.com", "user", "password")
        )
        conn.execute(
            "INSERT INTO users (username, email, role, password) VALUES (?, ?, ?, ?)",
            ("bob", "bob@company.com", "user", "letmein")
        )
    except sqlite3.IntegrityError:
        pass
    conn.commit()
    conn.close()


def get_user(user_id: int) -> dict | None:
    """Get user by ID — no caller auth check."""
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    user = conn.execute(
        "SELECT * FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    return dict(user) if user else None


def update_user(user_id: int, data: dict) -> bool:
    """Update any user field — no ownership or permission check."""
    conn = sqlite3.connect(DB)
    conn.execute(
        "UPDATE users SET email=?, phone=? WHERE id=?",
        (data.get("email"), data.get("phone"), user_id)
    )
    conn.commit()
    conn.close()
    return True


def delete_user(user_id: int) -> bool:
    """Hard delete — no admin check, no soft-delete."""
    conn = sqlite3.connect(DB)
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return True


def change_role(user_id: int, new_role: str) -> bool:
    """Change user role — no caller permission check at all."""
    conn = sqlite3.connect(DB)
    conn.execute(
        "UPDATE users SET role = ? WHERE id = ?", (new_role, user_id)
    )
    conn.commit()
    conn.close()
    return True


# AC-3 violation: permission check exists as a function but is never called
def _check_permission(caller_role: str, required_role: str) -> bool:
    """This exists but is never actually called from any route."""
    role_hierarchy = {"user": 1, "manager": 2, "admin": 3}
    return role_hierarchy.get(caller_role, 0) >= role_hierarchy.get(required_role, 999)
