# VoiceLedger — seed_db.py
# Copyright (C) 2026 Kartik Balla
# GNU General Public License v3 — see LICENSE for details.
"""
seed_db.py — Pre-populate voiceledger.db with sample meeting records.

Used so that the Past Meetings page shows content on Streamlit Cloud,
where real AI inference is unavailable.

Run with:  uv run python seed_db.py
"""

import os
import uuid
from datetime import datetime, timedelta

from database import init_db, save_meeting

SAMPLE_MEETINGS = [
    {
        "meeting_id": str(uuid.uuid4()),
        "timestamp": (datetime.now() - timedelta(days=2)).isoformat(),
        "duration_seconds": 182,
        "audio_filename": "sprint_planning_june26.mp3",
        "transcript": (
            "[0.00s-15.00s] Kartik: Let's start the sprint planning for VoiceLedger Phase 2.\n"
            "[15.00s-40.00s] Alice: I'll work on the SQLite schema and database layer today. "
            "Should be done by evening.\n"
            "[40.00s-90.00s] Kartik: Great. I'll tackle the Streamlit UI — both the upload page "
            "and the past meetings browser. We also need the extractor to handle retry logic.\n"
            "[90.00s-130.00s] Alice: Agreed. Let's also add pytest tests covering all three modules. "
            "I'll mock the LLM calls so CI passes without a real GGUF.\n"
            "[130.00s-182.00s] Kartik: Perfect. Deadline is noon. Any blockers? "
            "Alice: No blockers. Kartik: Great, let's get to it."
        ),
        "summary": (
            "The team held a sprint planning session for VoiceLedger Phase 2. "
            "Alice is taking the database layer and tests while Kartik handles the UI and extractor. "
            "All tasks are due by noon with no current blockers."
        ),
        "speakers": ["Kartik", "Alice"],
        "action_items": [
            {"owner": "Alice", "task": "Implement SQLite schema and database.py", "due": "noon"},
            {
                "owner": "Kartik",
                "task": "Build Streamlit UI — upload and past meetings pages",
                "due": "noon",
            },
            {"owner": "Alice", "task": "Write pytest tests with mocked LLM/Whisper", "due": "noon"},
        ],
        "decisions": [
            "Use SQLite with row_factory for all database operations.",
            "Mock all AI model calls in pytest to keep CI fast.",
            "Phase 2 deadline is noon on June 28.",
        ],
        "tags": ["sprint-planning", "phase-2", "sqlite", "streamlit", "testing"],
    },
    {
        "meeting_id": str(uuid.uuid4()),
        "timestamp": (datetime.now() - timedelta(days=1)).isoformat(),
        "duration_seconds": 95,
        "audio_filename": "architecture_review_june27.wav",
        "transcript": (
            "[0.00s-20.00s] Kartik: Quick architecture review before we push to GitLab. "
            "The pipeline needs 10 real checks.\n"
            "[20.00s-55.00s] Alice: I reviewed the .gitlab-ci.yml draft. "
            "The safety CLI changed — we should use 'safety scan' not 'safety check' in CI.\n"
            "[55.00s-75.00s] Kartik: Good catch. Also mypy needs --ignore-missing-imports "
            "otherwise it will fail on third-party stubs.\n"
            "[75.00s-95.00s] Alice: And isort needs profile=black in pyproject.toml "
            "to avoid conflicts with the black formatter. Kartik: Will fix that now."
        ),
        "summary": (
            "The team conducted a focused architecture review of the GitLab CI/CD pipeline configuration. "
            "Several known failure patterns were identified and corrective fixes were agreed upon. "
            "All fixes will be applied before the next push."
        ),
        "speakers": ["Kartik", "Alice"],
        "action_items": [
            {
                "owner": "Kartik",
                "task": "Change 'safety check' to 'safety scan' in .gitlab-ci.yml",
                "due": "today",
            },
            {
                "owner": "Kartik",
                "task": "Add --ignore-missing-imports to mypy CI job",
                "due": "today",
            },
            {
                "owner": "Kartik",
                "task": "Add isort profile=black to pyproject.toml",
                "due": "today",
            },
        ],
        "decisions": [
            "Use 'safety scan' CLI syntax (safety v3+).",
            "All mypy jobs use --ignore-missing-imports flag.",
            "isort profile must be set to 'black' to avoid formatting conflicts.",
        ],
        "tags": ["ci-cd", "gitlab", "architecture", "pipeline", "mypy", "isort"],
    },
    {
        "meeting_id": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(),
        "duration_seconds": 67,
        "audio_filename": "pre_submission_checklist.m4a",
        "transcript": (
            "[0.00s-15.00s] Kartik: Pre-submission checklist run-through. "
            "CI pipeline green?\n"
            "[15.00s-35.00s] Alice: All 10 checks passing. Black, ruff, isort, mypy, "
            "bandit, safety scan, pytest, changelog, contributing, license — all green.\n"
            "[35.00s-50.00s] Kartik: README updated with Streamlit Cloud URL? "
            "Alice: Yes, and the badges are in place.\n"
            "[50.00s-67.00s] Kartik: Pre-commit hooks installed and passing? "
            "Alice: Confirmed. We're ready to tag v0.1.0 and submit."
        ),
        "summary": (
            "Final pre-submission checklist completed successfully. "
            "All 10 CI checks are green, README is updated with the live URL and badges, "
            "and pre-commit hooks are confirmed passing. The project is ready for v0.1.0 tagging."
        ),
        "speakers": ["Kartik", "Alice"],
        "action_items": [
            {"owner": "Kartik", "task": "Tag commit as v0.1.0 and push to GitLab", "due": "3 PM"},
            {
                "owner": "Kartik",
                "task": "Submit hackathon entry with GitLab URL and live demo link",
                "due": "3 PM",
            },
        ],
        "decisions": [
            "VoiceLedger v0.1.0 is ready for submission.",
            "Git tag v0.1.0 to be created immediately after this meeting.",
        ],
        "tags": ["submission", "phase-3", "ci-cd", "v0.1.0", "pre-commit"],
    },
]


if __name__ == "__main__":
    print("VoiceLedger — Seed Database")
    print("=" * 50)
    init_db()
    for i, meeting in enumerate(SAMPLE_MEETINGS, 1):
        ok = save_meeting(meeting)
        status = "✅" if ok else "❌"
        print(f"  {status} Inserted meeting {i}: {meeting['audio_filename']}")
    print()
    print(
        f"Database seeded at: {os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voiceledger.db')}"
    )
    print("You can now run: uv run streamlit run app.py")
