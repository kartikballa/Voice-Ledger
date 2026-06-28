# Changelog

All notable changes to VoiceLedger are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

---

## [0.1.0] — 2026-06-28

### Added

#### Phase 1 — Spec Kit
- `README.md` with full project overview, tech stack, JSON schema, and run instructions
- `SPEC.md` with functional/non-functional requirements, Mermaid architecture diagram, SQLite schema, and risk table
- `ISSUES.md` with all 12 GitLab issues formatted for REST API creation
- `WORK_PLAN.md` with solo developer timeline across all three phases
- `CONTRIBUTING.md` with prerequisites, setup, commit format, and contribution rules
- `CHANGELOG.md` initial stub
- `LICENSE` — GNU General Public License v3
- `.gitignore` covering GGUF models, database files, audio files, virtual environments
- `schema.py` — canonical JSON schema definition and `validate_meeting()` / `validate_schema()` validators
- `pyproject.toml` — uv-compatible project config with pinned runtime and dev dependencies
- `push_and_setup.sh` — GitLab sync script (remote add, push, issue creation via REST API)

#### Phase 2 — Working MVP
- `transcriber.py` — `transcribe_audio()` using faster-whisper base model (int8, CPU-only)
  - `get_audio_duration()` via pydub
  - HF_HOME redirected to `models/` at module load time
  - Graceful mock fallback when faster-whisper is unavailable
- `extractor.py` — `extract_structure()` using llama-cpp-python + Phi-3-mini Q4_K_M GGUF
  - Module-level model cache (no re-load on every call)
  - JSON parse retry with simplified prompt (1 retry)
  - Empty-structure fallback with `extraction_failed=True` flag; never raises
- `database.py` — SQLite persistence layer
  - Five-table schema: `meetings`, `speakers`, `action_items`, `decisions`, `tags`
  - `init_db()`, `save_meeting()`, `get_meeting()`, `get_all_meetings()`, `search_meetings()`
  - Transactional insert with rollback on failure
  - Absolute `DB_PATH` (no working-directory dependency)
- `app.py` — Streamlit UI
  - Two pages: **New Meeting** and **Past Meetings**
  - Cloud detection via `STREAMLIT_SHARING_MODE` environment variable
  - Offline-only banner on Streamlit Cloud
  - File uploader (MP3/WAV/M4A) + st-audiorec mic recording
  - Full pipeline: transcribe → extract → validate → save
  - JSON export download button per meeting record
- `download_models.py` — idempotent one-time model download script
  - Pre-warms faster-whisper cache in `models/whisper/`
  - Downloads Phi-3-mini Q4_K_M GGUF via `huggingface-hub`
- `seed_db.py` — seeds `voiceledger.db` with 3 realistic sample meeting records for cloud demo
- `models/.gitkeep` — tracks `models/` folder without committing binary files
- `samples/README.md` — guide for creating test audio recordings
- `tests/test_transcriber.py` — unit tests with mocked WhisperModel
- `tests/test_extractor.py` — unit tests with mocked Llama; covers retry and fallback paths
- `tests/test_database.py` — unit tests with isolated `tmp_db` fixture; covers all CRUD functions

#### Phase 3 — Repo Audit
- `.pre-commit-config.yaml` — trailing-whitespace, end-of-file-fixer, check-yaml, check-json,
  check-merge-conflict, no-commit-to-branch, ruff (--fix), black, isort
- `.gitlab-ci.yml` — 10 real CI checks: black, ruff, isort, mypy, bandit, safety scan,
  pytest, changelog-check, contributing-check, license-check
- `pyproject.toml` — extended with `[project.optional-dependencies] dev` and tool configs
  for black, ruff, isort (profile=black), mypy (ignore_missing_imports), pytest

### Changed
- `.gitignore` updated to add `*.bin`, `models/*` (with `!models/.gitkeep` exception),
  `!voiceledger.db` exception for seeded demo database, `samples/*` (with `!samples/README.md`)
- `database.py` — `DB_PATH` fixed to absolute path; added `get_all_meetings()`
- `schema.py` — added `validate_meeting` alias and `default_meeting()` helper

### Notes
- All AI inference runs 100% locally (CPU-only, no cloud APIs)
- Tested against faster-whisper 1.x and llama-cpp-python 0.2.80+
- Streamlit Cloud deployment shows offline-mode banner (models unavailable in cloud)
