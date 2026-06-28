# VoiceLedger — database.py
# Copyright (C) 2026 Kartik Balla
# GNU General Public License v3 — see LICENSE for details.
"""
database.py — SQLite persistence layer for VoiceLedger.

All meeting data is stored in a local SQLite database (voiceledger.db).
JSON list fields are serialised as JSON strings in the meetings table.
The search_meetings() function uses SQL LIKE for simple full-text search.
"""

import os
import sqlite3
from typing import Any, Dict, List

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voiceledger.db")


def get_connection():
    """
    Establish and return a connection to the SQLite database.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Initialize SQLite database and construct tables if they do not exist.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Meetings table: holds core metadata and raw text
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS meetings (
        meeting_id TEXT PRIMARY KEY,
        timestamp TEXT NOT NULL,
        duration_seconds INTEGER NOT NULL,
        audio_filename TEXT NOT NULL,
        transcript TEXT NOT NULL,
        summary TEXT NOT NULL
    );
    """)

    # Speakers table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS speakers (
        meeting_id TEXT NOT NULL,
        speaker_name TEXT NOT NULL,
        PRIMARY KEY (meeting_id, speaker_name),
        FOREIGN KEY (meeting_id) REFERENCES meetings (meeting_id) ON DELETE CASCADE
    );
    """)

    # Action items table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS action_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        meeting_id TEXT NOT NULL,
        owner TEXT NOT NULL,
        task TEXT NOT NULL,
        due TEXT,
        FOREIGN KEY (meeting_id) REFERENCES meetings (meeting_id) ON DELETE CASCADE
    );
    """)

    # Decisions table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS decisions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        meeting_id TEXT NOT NULL,
        decision TEXT NOT NULL,
        FOREIGN KEY (meeting_id) REFERENCES meetings (meeting_id) ON DELETE CASCADE
    );
    """)

    # Tags table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tags (
        meeting_id TEXT NOT NULL,
        tag TEXT NOT NULL,
        PRIMARY KEY (meeting_id, tag),
        FOREIGN KEY (meeting_id) REFERENCES meetings (meeting_id) ON DELETE CASCADE
    );
    """)

    conn.commit()
    conn.close()


def save_meeting(data: Dict[str, Any]) -> bool:
    """
    Saves a structured meeting record to the SQLite database.
    Accepts data dictionary conforming to the JSON schema.
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        # Insert into meetings
        cursor.execute(
            """
        INSERT OR REPLACE INTO meetings (meeting_id, timestamp, duration_seconds, audio_filename, transcript, summary)
        VALUES (?, ?, ?, ?, ?, ?);
        """,
            (
                data["meeting_id"],
                data["timestamp"],
                data["duration_seconds"],
                data["audio_filename"],
                data["transcript"],
                data["summary"],
            ),
        )

        # Clear existing relations in case of updates (replace mode)
        cursor.execute("DELETE FROM speakers WHERE meeting_id = ?", (data["meeting_id"],))
        cursor.execute("DELETE FROM action_items WHERE meeting_id = ?", (data["meeting_id"],))
        cursor.execute("DELETE FROM decisions WHERE meeting_id = ?", (data["meeting_id"],))
        cursor.execute("DELETE FROM tags WHERE meeting_id = ?", (data["meeting_id"],))

        # Insert speakers
        for speaker in data.get("speakers", []):
            cursor.execute(
                """
            INSERT INTO speakers (meeting_id, speaker_name)
            VALUES (?, ?);
            """,
                (data["meeting_id"], speaker),
            )

        # Insert action items
        for item in data.get("action_items", []):
            cursor.execute(
                """
            INSERT INTO action_items (meeting_id, owner, task, due)
            VALUES (?, ?, ?, ?);
            """,
                (data["meeting_id"], item["owner"], item["task"], item["due"]),
            )

        # Insert decisions
        for decision in data.get("decisions", []):
            cursor.execute(
                """
            INSERT INTO decisions (meeting_id, decision)
            VALUES (?, ?);
            """,
                (data["meeting_id"], decision),
            )

        # Insert tags
        for tag in data.get("tags", []):
            cursor.execute(
                """
            INSERT INTO tags (meeting_id, tag)
            VALUES (?, ?);
            """,
                (data["meeting_id"], tag),
            )

        conn.commit()
        return True
    except Exception as e:
        print(f"Database insertion failed: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()


def get_meeting(meeting_id: str) -> Dict[str, Any]:
    """
    Retrieves a fully structured meeting dictionary by meeting_id.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM meetings WHERE meeting_id = ?", (meeting_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return {}

    meeting = dict(row)

    # Retrieve speakers
    cursor.execute("SELECT speaker_name FROM speakers WHERE meeting_id = ?", (meeting_id,))
    meeting["speakers"] = [r["speaker_name"] for r in cursor.fetchall()]

    # Retrieve action items
    cursor.execute("SELECT owner, task, due FROM action_items WHERE meeting_id = ?", (meeting_id,))
    meeting["action_items"] = [dict(r) for r in cursor.fetchall()]

    # Retrieve decisions
    cursor.execute("SELECT decision FROM decisions WHERE meeting_id = ?", (meeting_id,))
    meeting["decisions"] = [r["decision"] for r in cursor.fetchall()]

    # Retrieve tags
    cursor.execute("SELECT tag FROM tags WHERE meeting_id = ?", (meeting_id,))
    meeting["tags"] = [r["tag"] for r in cursor.fetchall()]

    conn.close()
    return meeting


def search_meetings(query: str = "") -> List[Dict[str, Any]]:
    """
    Searches meetings matching query in transcripts or summary.
    """
    conn = get_connection()
    cursor = conn.cursor()

    if query:
        cursor.execute(
            """
        SELECT * FROM meetings
        WHERE transcript LIKE ? OR summary LIKE ?
        ORDER BY timestamp DESC;
        """,
            (f"%{query}%", f"%{query}%"),
        )
    else:
        cursor.execute("SELECT * FROM meetings ORDER BY timestamp DESC;")

    rows = cursor.fetchall()
    meetings = []
    for r in rows:
        meeting_id = r["meeting_id"]
        # Quick summary assembly
        meeting = dict(r)

        # Add tags & speakers
        c2 = conn.cursor()
        c2.execute("SELECT tag FROM tags WHERE meeting_id = ?", (meeting_id,))
        meeting["tags"] = [x["tag"] for x in c2.fetchall()]

        c2.execute("SELECT speaker_name FROM speakers WHERE meeting_id = ?", (meeting_id,))
        meeting["speakers"] = [x["speaker_name"] for x in c2.fetchall()]

        meetings.append(meeting)

    conn.close()
    return meetings


def get_all_meetings() -> List[Dict[str, Any]]:
    """
    Return all meetings ordered by timestamp descending.
    Equivalent to search_meetings() with an empty query.
    """
    return search_meetings("")
