# VoiceLedger — tests/test_database.py
# Copyright (C) 2026 Kartik Balla
# GNU General Public License v3 — see LICENSE for details.
"""
Unit tests for database.py.

Uses a temporary in-memory / file-based SQLite database so tests are
fully isolated and do not touch the real voiceledger.db.
"""

import os
import sys
import uuid
from datetime import datetime
from unittest.mock import patch

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import database

SAMPLE_MEETING: dict = {
    "meeting_id": str(uuid.uuid4()),
    "timestamp": datetime.now().isoformat(),
    "duration_seconds": 120,
    "audio_filename": "test_meeting.wav",
    "transcript": "Kartik: Let's test the database layer thoroughly.",
    "summary": "A quick database test meeting.",
    "speakers": ["Kartik", "Alice"],
    "action_items": [
        {"owner": "Kartik", "task": "Write database tests", "due": "today"}
    ],
    "decisions": ["Use pytest for all tests"],
    "tags": ["testing", "database"],
}


@pytest.fixture
def tmp_db(tmp_path):
    """Patch DB_PATH to a temporary file so each test is isolated."""
    db_file = str(tmp_path / "test_voiceledger.db")
    with patch.object(database, "DB_PATH", db_file):
        database.init_db()
        yield db_file


class TestInitDb:
    def test_creates_meetings_table(self, tmp_db: str) -> None:
        """init_db() must create the meetings table."""
        import sqlite3

        with sqlite3.connect(tmp_db) as conn:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='meetings'"
            )
            assert cursor.fetchone() is not None, "meetings table must exist"

    def test_creates_all_five_tables(self, tmp_db: str) -> None:
        """init_db() must create all five tables."""
        import sqlite3

        expected = {"meetings", "speakers", "action_items", "decisions", "tags"}
        with sqlite3.connect(tmp_db) as conn:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
            existing = {row[0] for row in cursor.fetchall()}
        assert expected.issubset(existing), f"Missing tables: {expected - existing}"


class TestSaveAndRetrieveMeeting:
    def test_save_meeting_returns_true(self, tmp_db: str) -> None:
        """save_meeting() must return True on success."""
        with patch.object(database, "DB_PATH", tmp_db):
            result = database.save_meeting(SAMPLE_MEETING)
        assert result is True

    def test_saved_meeting_is_retrievable(self, tmp_db: str) -> None:
        """A saved meeting must be returned by get_meeting()."""
        with patch.object(database, "DB_PATH", tmp_db):
            database.save_meeting(SAMPLE_MEETING)
            fetched = database.get_meeting(SAMPLE_MEETING["meeting_id"])

        assert fetched is not None
        assert fetched["meeting_id"] == SAMPLE_MEETING["meeting_id"]
        assert fetched["audio_filename"] == SAMPLE_MEETING["audio_filename"]

    def test_saved_meeting_appears_in_get_all(self, tmp_db: str) -> None:
        """get_all_meetings() must include a saved meeting."""
        with patch.object(database, "DB_PATH", tmp_db):
            database.save_meeting(SAMPLE_MEETING)
            all_meetings = database.get_all_meetings()

        ids = [m["meeting_id"] for m in all_meetings]
        assert SAMPLE_MEETING["meeting_id"] in ids

    def test_speakers_preserved(self, tmp_db: str) -> None:
        """Speaker list must round-trip through save/get correctly."""
        with patch.object(database, "DB_PATH", tmp_db):
            database.save_meeting(SAMPLE_MEETING)
            fetched = database.get_meeting(SAMPLE_MEETING["meeting_id"])

        assert set(fetched["speakers"]) == set(SAMPLE_MEETING["speakers"])

    def test_action_items_preserved(self, tmp_db: str) -> None:
        """Action items must round-trip correctly."""
        with patch.object(database, "DB_PATH", tmp_db):
            database.save_meeting(SAMPLE_MEETING)
            fetched = database.get_meeting(SAMPLE_MEETING["meeting_id"])

        assert len(fetched["action_items"]) == len(SAMPLE_MEETING["action_items"])
        assert fetched["action_items"][0]["owner"] == SAMPLE_MEETING["action_items"][0]["owner"]


class TestSearchMeetings:
    def test_search_returns_matching_results(self, tmp_db: str) -> None:
        """search_meetings() must return results matching the transcript keyword."""
        with patch.object(database, "DB_PATH", tmp_db):
            database.save_meeting(SAMPLE_MEETING)
            results = database.search_meetings("database layer")

        assert len(results) >= 1
        ids = [r["meeting_id"] for r in results]
        assert SAMPLE_MEETING["meeting_id"] in ids

    def test_search_empty_query_returns_all(self, tmp_db: str) -> None:
        """Empty query must return all meetings."""
        with patch.object(database, "DB_PATH", tmp_db):
            database.save_meeting(SAMPLE_MEETING)
            results = database.search_meetings("")

        assert len(results) >= 1

    def test_search_no_match_returns_empty(self, tmp_db: str) -> None:
        """Non-matching query must return an empty list."""
        with patch.object(database, "DB_PATH", tmp_db):
            database.save_meeting(SAMPLE_MEETING)
            results = database.search_meetings("xyzzy_no_match_ever")

        assert results == []

    def test_save_returns_false_on_bad_data(self, tmp_db: str) -> None:
        """save_meeting() with missing required fields must return False, not raise."""
        with patch.object(database, "DB_PATH", tmp_db):
            result = database.save_meeting({"meeting_id": "bad-data"})
        assert result is False
