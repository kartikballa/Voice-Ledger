# VoiceLedger — Technical Specification

**Version:** 0.1.0 (MVP)
**Date:** June 28, 2026
**Author:** Kartik Balla (BITS Pilani)
**Hackathon:** CPU-First AI Hackathon by Swecha

---

## Table of Contents

1. [Functional Requirements](#1-functional-requirements)
2. [Non-Functional Requirements](#2-non-functional-requirements)
3. [Architecture Diagram](#3-architecture-diagram)
4. [Data Schema](#4-data-schema)
5. [Component Breakdown](#5-component-breakdown)
6. [Known Risks and Mitigations](#6-known-risks-and-mitigations)
7. [Out of Scope for MVP](#7-out-of-scope-for-mvp)

---

## 1. Functional Requirements

### FR-01 — Audio Ingestion
- The system SHALL accept audio files in `.mp3`, `.wav`, and `.m4a` formats via a file upload widget.
- The system SHALL accept real-time microphone input via an in-browser recording widget (st-audiorec).
- The system SHALL display file metadata (name, duration, size) after a successful upload.
- The system SHALL reject files exceeding 500 MB with a clear error message.

### FR-02 — Transcription
- The system SHALL transcribe audio to text using `faster-whisper` running locally on CPU.
- The system SHALL support automatic language detection.
- The system SHALL display transcription progress in real-time via a Streamlit progress bar.
- The system SHALL expose word-level timestamps from the Whisper output.
- The system SHALL store the full raw transcript in the meeting record.

### FR-03 — Transcript Processing
- The system SHALL strip common filler words (um, uh, like, you know) from the normalized transcript.
- The system SHALL segment the transcript by speaker turn where diarization data is available.
- The system SHALL produce a cleaned transcript alongside the raw transcript.

### FR-04 — LLM-Based Structured Extraction
- The system SHALL pass the normalized transcript to a local quantized LLM (llama-cpp-python + Phi-3 GGUF).
- The system SHALL extract the following fields from the transcript:
  - `summary` (2–3 sentence paragraph)
  - `speakers` (list of identified speaker labels)
  - `action_items` (list of objects: `owner`, `task`, `due`)
  - `decisions` (list of strings)
  - `tags` (list of topic keywords)
- The LLM SHALL be prompted with a strict JSON output format instruction.
- The system SHALL validate LLM output against the defined JSON schema.
- On schema validation failure, the system SHALL retry the LLM call up to 2 times with an explicit correction prompt.

### FR-05 — Data Storage
- The system SHALL persist every processed meeting as a structured record in `voiceledger.db` (SQLite).
- The system SHALL assign a UUID v4 `meeting_id` to each record.
- The system SHALL record the ISO 8601 timestamp of processing.
- The system SHALL store the audio filename and duration in seconds.

### FR-06 — Search and Browse UI
- The system SHALL provide a "Past Meetings" page listing all records ordered by recency.
- The system SHALL support keyword search across `summary`, `transcript`, `tags`, and `decisions` fields.
- The system SHALL display each meeting record in a readable expanded view.
- The system SHALL allow the user to export any record as a JSON file.

### FR-07 — Cloud Deployment Fallback
- When deployed to Streamlit Cloud (without local models), the system SHALL detect the missing model files.
- The system SHALL display a clear "Offline Mode Only" message with installation instructions.
- The system SHALL NOT silently fail or throw unhandled exceptions in cloud mode.

---

## 2. Non-Functional Requirements

### NFR-01 — Offline-First
- The application MUST function with Wi-Fi completely disabled after initial model download.
- All AI inference, database reads/writes, and UI rendering MUST be local-only.
- No telemetry, analytics, or network requests SHALL occur during normal operation.
- The application MUST follow [Offline First](https://offlinefirst.org/) principles:
  - Local data is the source of truth.
  - Sync is opt-in, not automatic.
  - Graceful degradation when connectivity is absent.

### NFR-02 — CPU-Only Operation
- The application MUST run on commodity hardware with no GPU.
- faster-whisper MUST be configured with `compute_type="int8"` and `device="cpu"`.
- llama-cpp-python MUST be configured with `n_gpu_layers=0`.
- The application MUST NOT import CUDA-dependent libraries.

### NFR-03 — Latency Targets

| Operation | Target (typical hardware) | Hard Limit |
|-----------|--------------------------|-----------|
| 1-min audio → Whisper transcript | < 45 seconds | 2 minutes |
| Transcript → LLM extraction | < 60 seconds | 3 minutes |
| SQLite read (search) | < 500 ms | 2 seconds |
| SQLite write (insert) | < 200 ms | 1 second |
| Full pipeline (1 min audio) | < 2 minutes | 5 minutes |

### NFR-04 — Reliability & Error Handling
- Every long-running operation MUST display a progress indicator.
- The application MUST cache partial results — if the LLM call fails, the raw transcript MUST still be saved.
- The application MUST NOT hang silently — all blocking operations MUST have a timeout.
- LLM schema validation failures MUST trigger a retry, not a crash.

### NFR-05 — Resource Constraints
- Peak RAM usage MUST stay below 4 GB on a system with 8 GB RAM.
- Disk footprint for models MUST be documented (Whisper base ≈ 145 MB, Phi-3 Q4_K_M ≈ 2.3 GB).
- The application MUST NOT spawn more threads than `os.cpu_count()`.

### NFR-06 — License Compliance
- The entire codebase MUST be licensed under GNU GPL v3.
- All dependencies MUST be compatible with GPL v3 (no proprietary licenses).
- GGUF model weights (Phi-3) are MIT licensed — compatible with GPL v3.

---

## 3. Architecture Diagram

```mermaid
flowchart TD
    A([🎙️ Audio Input\nUpload / Mic]) --> B[Ingestion Module\napp.py]

    B --> C{File Validation\nFormat · Size}
    C -- Invalid --> ERR1([❌ Error Message])
    C -- Valid --> D[Transcription Module\ntranscriber.py]

    D --> |faster-whisper int8 CPU| E[Raw Transcript\n+ Timestamps]
    E --> F[Processing Module\ntranscriber.py]
    F --> G[Normalized Transcript\nFillers removed · Speaker segments]

    G --> H[LLM Extraction Module\nextractor.py]
    H --> |llama-cpp-python\nPhi-3 Mini Q4_K_M| I{JSON Schema\nValidation\nschema.py}
    I -- Pass --> J[Structured Record]
    I -- Fail --> K[Retry with\nCorrection Prompt]
    K --> |Max 2 retries| I
    K -- Exhausted --> L[Partial Record\nRaw transcript only]

    J --> M[Storage Module\ndatabase.py]
    L --> M
    M --> |SQLite INSERT| N[(voiceledger.db)]

    N --> O[Search & Browse UI\napp.py]
    O --> P([👤 User Views\nPast Meetings])

    subgraph LOCAL ["🖥️ All running locally — No network calls"]
        D
        H
        M
        N
    end

    subgraph MODELS ["📦 Local Model Files"]
        W[faster-whisper\nbase/small GGUF]
        P3[Phi-3 Mini\nQ4_K_M GGUF]
    end

    D -.->|loads| W
    H -.->|loads| P3
```

---

## 4. Data Schema

### 4.1 SQLite Table: `meetings`

```sql
CREATE TABLE IF NOT EXISTS meetings (
    meeting_id        TEXT PRIMARY KEY,          -- UUID v4
    timestamp         TEXT NOT NULL,             -- ISO 8601 datetime
    duration_seconds  REAL NOT NULL DEFAULT 0,   -- Audio duration in seconds
    audio_filename    TEXT NOT NULL,             -- Original filename
    transcript        TEXT NOT NULL,             -- Full raw transcript
    summary           TEXT,                      -- 2-3 sentence summary
    processing_status TEXT NOT NULL DEFAULT 'pending',
    -- Values: 'pending' | 'transcribed' | 'extracted' | 'failed'
    created_at        TEXT NOT NULL              -- ISO 8601, set on insert
);
```

### 4.2 SQLite Table: `speakers`

```sql
CREATE TABLE IF NOT EXISTS speakers (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    meeting_id  TEXT NOT NULL REFERENCES meetings(meeting_id) ON DELETE CASCADE,
    label       TEXT NOT NULL                -- e.g. "Speaker 1", "Kartik"
);
```

### 4.3 SQLite Table: `action_items`

```sql
CREATE TABLE IF NOT EXISTS action_items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    meeting_id  TEXT NOT NULL REFERENCES meetings(meeting_id) ON DELETE CASCADE,
    owner       TEXT,                        -- Speaker label or name
    task        TEXT NOT NULL,
    due_date    TEXT                         -- ISO 8601 date or NULL
);
```

### 4.4 SQLite Table: `decisions`

```sql
CREATE TABLE IF NOT EXISTS decisions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    meeting_id  TEXT NOT NULL REFERENCES meetings(meeting_id) ON DELETE CASCADE,
    decision    TEXT NOT NULL
);
```

### 4.5 SQLite Table: `tags`

```sql
CREATE TABLE IF NOT EXISTS tags (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    meeting_id  TEXT NOT NULL REFERENCES meetings(meeting_id) ON DELETE CASCADE,
    tag         TEXT NOT NULL
);
```

### 4.6 SQLite Full-Text Search Index

```sql
-- FTS5 virtual table for fast keyword search
CREATE VIRTUAL TABLE IF NOT EXISTS meetings_fts USING fts5(
    meeting_id UNINDEXED,
    transcript,
    summary,
    content='meetings',
    content_rowid='rowid'
);

-- Triggers to keep FTS in sync
CREATE TRIGGER meetings_ai AFTER INSERT ON meetings BEGIN
    INSERT INTO meetings_fts(rowid, meeting_id, transcript, summary)
    VALUES (new.rowid, new.meeting_id, new.transcript, new.summary);
END;

CREATE TRIGGER meetings_ad AFTER DELETE ON meetings BEGIN
    INSERT INTO meetings_fts(meetings_fts, rowid, meeting_id, transcript, summary)
    VALUES ('delete', old.rowid, old.meeting_id, old.transcript, old.summary);
END;
```

### 4.7 Canonical JSON Output Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "MeetingRecord",
  "type": "object",
  "required": ["meeting_id", "timestamp", "duration_seconds", "audio_filename", "transcript"],
  "properties": {
    "meeting_id":        { "type": "string", "format": "uuid" },
    "timestamp":         { "type": "string", "format": "date-time" },
    "duration_seconds":  { "type": "number", "minimum": 0 },
    "audio_filename":    { "type": "string" },
    "transcript":        { "type": "string" },
    "summary":           { "type": ["string", "null"] },
    "speakers":          { "type": "array", "items": { "type": "string" } },
    "action_items": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["task"],
        "properties": {
          "owner": { "type": ["string", "null"] },
          "task":  { "type": "string" },
          "due":   { "type": ["string", "null"] }
        }
      }
    },
    "decisions": { "type": "array", "items": { "type": "string" } },
    "tags":      { "type": "array", "items": { "type": "string" } }
  }
}
```

---

## 5. Component Breakdown

### 5.1 Ingestion (`app.py`)

**Responsibility:** Accept audio input and route it through the pipeline.

| Sub-component | Description |
|--------------|-------------|
| File Upload Widget | `st.file_uploader` with accepted types: `mp3, wav, m4a` |
| Mic Recorder | `st-audiorec` component for browser-based recording |
| File Validator | Check MIME type, size limit (500 MB), duration estimate |
| Pipeline Orchestrator | Call transcriber → extractor → database in sequence |
| Progress Display | `st.progress` + `st.status` for each stage |

### 5.2 Transcription (`transcriber.py`)

**Responsibility:** Convert audio bytes to raw text + timestamps.

| Sub-component | Description |
|--------------|-------------|
| Model Loader | Load `faster-whisper` `WhisperModel("base", device="cpu", compute_type="int8")` |
| Audio Preprocessor | Convert uploaded bytes to 16kHz mono WAV using `pydub` |
| Transcription Engine | Call `model.transcribe()` with VAD filter enabled |
| Filler Word Remover | Regex-based strip of common fillers from normalized output |
| Speaker Segmenter | Partition transcript by segment timestamps (diarization future scope) |

### 5.3 LLM Extraction (`extractor.py`)

**Responsibility:** Parse transcript into structured JSON using a local LLM.

| Sub-component | Description |
|--------------|-------------|
| Model Loader | Load Phi-3 GGUF via `llama_cpp.Llama(model_path=..., n_gpu_layers=0)` |
| Prompt Builder | Build a structured extraction prompt with JSON schema embedded |
| Inference Runner | Call `llm.create_chat_completion()` with temperature=0.1 |
| Output Parser | Extract JSON from LLM response using regex + `json.loads()` |
| Schema Validator | Validate against `MeetingRecord` schema; retry on failure (max 2) |

### 5.4 Storage (`database.py`)

**Responsibility:** Persist records to SQLite and serve search queries.

| Sub-component | Description |
|--------------|-------------|
| Schema Initializer | `CREATE TABLE IF NOT EXISTS` on first run |
| Record Inserter | Transactional insert across all 5 tables |
| FTS Search | `SELECT ... FROM meetings_fts WHERE meetings_fts MATCH ?` |
| Record Fetcher | Reconstruct full `MeetingRecord` dict from normalized tables |
| Export Helper | Serialize record to JSON string for download |

### 5.5 UI Pages (`app.py`)

**Responsibility:** Provide a clean, navigable Streamlit interface.

| Page | Description |
|------|-------------|
| 🏠 Home / Record | Audio upload + mic recording + pipeline trigger |
| 📋 Past Meetings | Searchable list of all stored records |
| 🔍 Meeting Detail | Expandable view: transcript, summary, action items, decisions |
| ⚙️ Settings (future) | Model path configuration, language selection |

---

## 6. Known Risks and Mitigations

| # | Risk | Likelihood | Impact | Mitigation |
|---|------|-----------|--------|-----------|
| R1 | LLM hallucinates schema fields (invents keys, wrong types) | High | High | JSON schema validation + retry loop (max 2); fallback to raw transcript save |
| R2 | LLM output is not valid JSON (truncated, malformed) | Medium | High | Wrap output parse in try/except; use regex to extract JSON block from text |
| R3 | faster-whisper takes >5 min on long audio | Medium | Medium | Cap input at 60 min; chunk audio into 10-min segments; show real-time segment progress |
| R4 | GGUF model path not configured by user | High | High | Check model path at startup; show clear "Model not found" message with download instructions |
| R5 | SQLite concurrency issues (multiple browser tabs) | Low | Low | Use `check_same_thread=False` with a threading lock; single-writer pattern |
| R6 | pydub fails on certain codec formats | Medium | Low | Catch `CouldntDecodeError`; prompt user to re-export as WAV; bundle ffmpeg path hint |
| R7 | Streamlit Cloud deploy breaks with import of llama_cpp | High | Low | Guard all model imports with `try/except ImportError`; detect cloud env via `st.secrets` absence |
| R8 | Memory overflow on large audio files | Low | High | Stream audio in chunks; limit RAM via `n_ctx` parameter in llama-cpp; document hardware requirements |

---

## 7. Out of Scope for MVP

The following features are explicitly **out of scope** for the Phase 2 MVP submission:

| Feature | Reason Excluded |
|---------|----------------|
| Speaker diarization (who said what) | Requires `pyannote.audio` — GPU-optimized, complex setup |
| Real-time streaming transcription | Requires WebSocket infrastructure beyond Streamlit's scope |
| Multi-language UI | Localization complexity not warranted for hackathon |
| Cloud sync / backup | Contradicts offline-first principles (opt-in for Phase 3+) |
| User authentication / multi-user | Single-user local tool for MVP |
| Calendar integration (due date sync) | Requires OAuth, network — Phase 3 |
| Automated meeting joining (bots) | Out of scope for audio-file-based tool |
| Custom model fine-tuning | Compute-prohibitive for CPU-only constraint |
| Mobile app | Streamlit web UI is sufficient for hackathon demo |
| PDF/DOCX export | Phase 3 feature — JSON/SQLite is the primary output for MVP |
