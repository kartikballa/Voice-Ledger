# VoiceLedger — schema.py
# Copyright (C) 2026 Kartik Balla
# GNU General Public License v3 — see LICENSE for details.
"""
schema.py — Canonical JSON schema definition and validator for VoiceLedger meeting records.
"""

# Define the exact schema as requested by the user and SPEC.md
MEETING_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "MeetingStructuredOutput",
    "type": "object",
    "properties": {
        "meeting_id": {
            "type": "string",
            "format": "uuid",
            "description": "Unique identifier for the meeting",
        },
        "timestamp": {
            "type": "string",
            "format": "date-time",
            "description": "ISO8601 timestamp of when the meeting was recorded or processed",
        },
        "duration_seconds": {
            "type": "integer",
            "minimum": 0,
            "description": "Duration of the audio recording in seconds",
        },
        "audio_filename": {"type": "string", "description": "Name of the ingested audio file"},
        "transcript": {"type": "string", "description": "Full raw text transcription of the audio"},
        "summary": {
            "type": "string",
            "description": "A 2-3 sentence summary summarizing the meeting content",
        },
        "speakers": {
            "type": "array",
            "items": {"type": "string"},
            "description": "List of speakers identified in the transcript",
        },
        "action_items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "owner": {
                        "type": "string",
                        "description": "The person responsible for the action item",
                    },
                    "task": {
                        "type": "string",
                        "description": "Description of the task to be completed",
                    },
                    "due": {
                        "type": ["string", "null"],
                        "description": "Due date or timeframe, or null if none specified",
                    },
                },
                "required": ["owner", "task", "due"],
            },
            "description": "Action items extracted from the transcript",
        },
        "decisions": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Key decisions made during the meeting",
        },
        "tags": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Search tags and keywords for indexing",
        },
    },
    "required": [
        "meeting_id",
        "timestamp",
        "duration_seconds",
        "audio_filename",
        "transcript",
        "summary",
        "speakers",
        "action_items",
        "decisions",
        "tags",
    ],
}


def validate_schema(data):
    """
    Validates a dictionary against the meeting structured output schema.
    Returns True if valid, False otherwise.
    """
    # Simple Python-level schema validator (fallback/quick check)
    if not isinstance(data, dict):
        return False

    required_keys = [
        "meeting_id",
        "timestamp",
        "duration_seconds",
        "audio_filename",
        "transcript",
        "summary",
        "speakers",
        "action_items",
        "decisions",
        "tags",
    ]
    for key in required_keys:
        if key not in data:
            return False

    if not isinstance(data["speakers"], list):
        return False

    if not isinstance(data["action_items"], list):
        return False

    for item in data["action_items"]:
        if (
            not isinstance(item, dict)
            or "owner" not in item
            or "task" not in item
            or "due" not in item
        ):
            return False

    if not isinstance(data["decisions"], list):
        return False

    if not isinstance(data["tags"], list):
        return False

    return True


# Alias for convenience — app.py imports validate_meeting
validate_meeting = validate_schema


def default_meeting() -> dict:
    """Return a dict with all required fields set to safe defaults."""
    return {
        "meeting_id": "",
        "timestamp": "",
        "duration_seconds": 0,
        "audio_filename": "",
        "transcript": "",
        "summary": "",
        "speakers": [],
        "action_items": [],
        "decisions": [],
        "tags": [],
    }
