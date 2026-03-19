"""
Vulnerable Flask app — AC-3 Access Enforcement NOT implemented.
Every admin and user-data route is publicly accessible.
"""
from flask import Flask, jsonify, request, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "hardcoded_secret_123"   # AC-3 violation: hardcoded secret

DB = "users.db"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


# ─────────────────────────────────────────────
# PUBLIC routes (these are OK)
# ─────────────────────────────────────────────

@app.route("/")
def index():
    return jsonify({"message": "Welcome to the app"})


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


# ─────────────────────────────────────────────
# AC-3 VIOLATIONS — no auth decorator on any of these
# ─────────────────────────────────────────────

@app.route("/api/admin/users")
def list_all_users():
    """Lists ALL users — no authentication required. Anyone can call this."""
    db = get_db()
    users = db.execute("SELECT id, username, email, role FROM users").fetchall()
    return jsonify([dict(u) for u in users])


@app.route("/api/admin/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    """Deletes any user — no admin role check at all."""
    db = get_db()
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    return jsonify({"deleted": user_id})


@app.route("/api/admin/users/<int:user_id>/role", methods=["POST"])
def change_user_role(user_id):
    """Changes user role — completely unprotected endpoint."""
    new_role = request.json.get("role", "user")
    db = get_db()
    db.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, user_id))
    db.commit()
    return jsonify({"updated": user_id, "role": new_role})


@app.route("/api/admin/config")
def get_system_config():
    """Returns system configuration — exposed to anyone."""
    return jsonify({
        "db_host": os.getenv("DB_HOST", "localhost"),
        "debug": True,
        "secret_key": app.secret_key,   # leaks secret key
        "admin_email": "admin@company.com",
    })


@app.route("/api/users/<int:user_id>/profile")
def get_user_profile(user_id):
    """Returns another user's profile — no ownership check."""
    db = get_db()
    user = db.execute(
        "SELECT id, username, email, role, phone FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()
    if not user:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(user))


@app.route("/api/users/<int:user_id>/profile", methods=["PUT"])
def update_user_profile(user_id):
    """Updates any user's profile — no auth, no ownership check."""
    data = request.json or {}
    db = get_db()
    db.execute(
        "UPDATE users SET email = ?, phone = ? WHERE id = ?",
        (data.get("email"), data.get("phone"), user_id)
    )
    db.commit()
    return jsonify({"updated": user_id})


@app.route("/api/reports/financial")
def financial_report():
    """Sensitive financial report — no role check."""
    return jsonify({
        "revenue": 1_500_000,
        "expenses": 900_000,
        "profit": 600_000,
        "employee_salaries": {"ceo": 250000, "engineer": 95000},
    })


@app.route("/api/reports/audit-log")
def audit_log():
    """Full audit log — no authentication required."""
    db = get_db()
    logs = db.execute("SELECT * FROM audit_log ORDER BY ts DESC LIMIT 100").fetchall()
    return jsonify([dict(l) for l in logs])


@app.route("/api/settings/database", methods=["POST"])
def update_database_settings():
    """Changes database settings — completely open endpoint."""
    data = request.json or {}
    return jsonify({"applied": data})


# ─────────────────────────────────────────────
# Login exists but is not enforced anywhere
# ─────────────────────────────────────────────

@app.route("/login", methods=["POST"])
def login():
    data = request.json or {}
    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE username = ? AND password = ?",
        (data.get("username"), data.get("password"))   # plain text password
    ).fetchone()
    if user:
        session["user_id"] = user["id"]
        session["role"] = user["role"]
        return jsonify({"status": "logged in"})
    return jsonify({"error": "invalid credentials"}), 401


@app.route("/logout")
def logout():
    session.clear()
    return jsonify({"status": "logged out"})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
