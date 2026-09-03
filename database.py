"""
database.py — SQLite layer for two things:
  1. Users (signup/signin) — id, name, email, hashed password
  2. Each resume analysis, tied to the user who ran it, so dashboard/
     history/reports are personal instead of one shared list.
"""

import sqlite3
import os
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "database")

# Create the database directory if it does not exist
os.makedirs(DB_DIR, exist_ok=True)

DB_PATH = os.path.join(DB_DIR, "resumelens.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            resume_filename TEXT NOT NULL,
            match_score REAL NOT NULL,
            skill_match_score REAL,
            matched_skills TEXT,
            missing_skills TEXT,
            suggestions TEXT,
            quality_checks TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    # Simple migration for databases created before quality_checks existed —
    # SQLite has no "ADD COLUMN IF NOT EXISTS", so we just try and ignore
    # the error if the column is already there.
    try:
        conn.execute("ALTER TABLE analysis_history ADD COLUMN quality_checks TEXT")
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()


# ------------------------------------------------------- Users

def create_user(full_name: str, email: str, password_hash: str) -> int:
    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO users (full_name, email, password_hash, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (full_name, email.lower().strip(), password_hash, datetime.utcnow().isoformat()),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def get_user_by_email(email: str):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE email = ?", (email.lower().strip(),)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_id(user_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_user_name(user_id: int, full_name: str):
    conn = get_connection()
    conn.execute("UPDATE users SET full_name = ? WHERE id = ?", (full_name, user_id))
    conn.commit()
    conn.close()


def update_user_password(user_id: int, new_password_hash: str):
    conn = get_connection()
    conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_password_hash, user_id))
    conn.commit()
    conn.close()


# ------------------------------------------------------- Analysis history

def save_analysis(result: dict, user_id: int = None) -> int:
    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO analysis_history
            (user_id, resume_filename, match_score, skill_match_score, matched_skills,
             missing_skills, suggestions, quality_checks, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            result["resume_filename"],
            result["match_score"],
            result.get("skill_match_score"),
            json.dumps(result["matched_skills"]),
            json.dumps(result["missing_skills"]),
            json.dumps(result["suggestions"]),
            json.dumps(result.get("quality_checks", {})),
            datetime.utcnow().isoformat(),
        ),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def _parse_entry(row) -> dict:
    entry = dict(row)
    entry["matched_skills"] = json.loads(entry.get("matched_skills") or "[]")
    entry["missing_skills"] = json.loads(entry.get("missing_skills") or "[]")
    entry["suggestions"] = json.loads(entry.get("suggestions") or "[]")
    entry["quality_checks"] = json.loads(entry.get("quality_checks") or "{}")
    return entry


def get_analysis_by_id(analysis_id: int, user_id: int = None):
    """
    Fetch a single analysis by id. If user_id is given, only returns it
    when it actually belongs to that user (so people can't download or
    view someone else's report just by guessing an id).
    """
    conn = get_connection()
    if user_id is not None:
        row = conn.execute(
            "SELECT * FROM analysis_history WHERE id = ? AND user_id = ?",
            (analysis_id, user_id),
        ).fetchone()
    else:
        row = conn.execute(
            "SELECT * FROM analysis_history WHERE id = ?", (analysis_id,)
        ).fetchone()
    conn.close()

    if row is None:
        return None
    return _parse_entry(row)


def get_history(user_id: int, limit: int = 20) -> list:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM analysis_history WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit),
    ).fetchall()
    conn.close()
    return [_parse_entry(row) for row in rows]


def get_stats(user_id: int) -> dict:
    conn = get_connection()
    row = conn.execute(
        """
        SELECT COUNT(*) as total_count,
               AVG(match_score) as avg_score,
               MAX(match_score) as best_score
        FROM analysis_history WHERE user_id = ?
        """,
        (user_id,),
    ).fetchone()
    conn.close()

    total_count = row["total_count"] or 0
    avg_score = round(row["avg_score"], 1) if row["avg_score"] is not None else 0
    best_score = round(row["best_score"], 1) if row["best_score"] is not None else 0

    return {
        "total_count": total_count,
        "avg_score": avg_score,
        "best_score": best_score,
    }


def get_score_trend(user_id: int, limit: int = 8) -> list:
    """
    Return the user's last few scores in oldest-to-newest order, so the
    dashboard chart can show whether their scores are improving over time.
    """
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT match_score, created_at FROM analysis_history
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT ?
        """,
        (user_id, limit),
    ).fetchall()
    conn.close()

    rows = list(reversed(rows))

    return [
        {"date": row["created_at"][:10], "score": row["match_score"]}
        for row in rows
    ]


def get_top_missing_skills(user_id: int, limit: int = 5) -> list:
    """
    Look across every one of the user's past analyses and find which
    missing skills come up most often — a simple "what to learn next" list.
    """
    conn = get_connection()
    rows = conn.execute(
        "SELECT missing_skills FROM analysis_history WHERE user_id = ?",
        (user_id,),
    ).fetchall()
    conn.close()

    skill_counts = {}
    for row in rows:
        skills = json.loads(row["missing_skills"] or "[]")
        for skill in skills:
            skill_counts[skill] = skill_counts.get(skill, 0) + 1

    sorted_skills = sorted(skill_counts.items(), key=lambda pair: pair[1], reverse=True)
    return [{"skill": skill, "count": count} for skill, count in sorted_skills[:limit]]
