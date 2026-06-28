# VoiceLedger 🎙️

> **Record it. Structure it. Own it.**
> Offline-first meeting intelligence powered by local AI.

[![Pipeline Status](https://code.swecha.org/kartik.balla/vocab_ledger/badges/main/pipeline.svg)](https://code.swecha.org/kartik.balla/vocab_ledger/-/pipelines)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Offline First](https://img.shields.io/badge/offline-first-green.svg)](https://offlinefirst.org/)
[![CPU Only](https://img.shields.io/badge/CPU-only%20(no%20GPU)-orange.svg)]()
[![Hackathon: CPU-First AI by Swecha](https://img.shields.io/badge/Hackathon-CPU--First%20AI%20by%20Swecha-purple.svg)]()

---

## What is VoiceLedger?

Meetings produce decisions, action items, and context — but most of that disappears the moment the call ends. VoiceLedger solves this by turning any audio recording (meetings, lectures, voice memos) into a **structured, searchable, local-first database record** — with zero cloud dependency and zero data leaving your device.

### The Problem

- 📋 Meeting notes are manual, incomplete, and inconsistent
- ☁️ Cloud-based transcription tools (Otter.ai, Fireflies) require internet + sacrifice privacy
- 🤖 AI meeting tools rely on proprietary APIs — no offline access, no data ownership
- 🗃️ Unstructured transcripts aren't actionable — you can't query "what did we decide last Tuesday?"

### The Solution

VoiceLedger runs **entirely on your CPU** — no GPU required, no Wi-Fi needed after setup:

1. Drop in any audio file (or record from mic)
2. Get a fully structured JSON record with speakers, summary, action items, and decisions
3. Everything stored in a local SQLite database you own

---

## How It Works

VoiceLedger follows a 5-stage pipeline — all running locally:

```
Audio Input
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│  Stage 1: INGESTION                                             │
│  Upload .mp3/.wav/.m4a via Streamlit UI, or record from mic    │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Stage 2: TRANSCRIPTION                                         │
│  faster-whisper (int8 quantized, CPU) → raw transcript text    │
│  Model: base or small | Language detection: automatic          │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Stage 3: PROCESSING                                            │
│  Normalize transcript: strip fillers, segment by speaker turn  │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Stage 4: TRANSFORMATION (LLM Extraction)                       │
│  llama-cpp-python + Phi-3 Mini GGUF (Q4_K_M, CPU)             │
│  Extracts: summary · speakers · action items · decisions · tags │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  Stage 5: STORAGE & RETRIEVAL                                   │
│  SQLite (voiceledger.db) — browse and search past meetings     │
└─────────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Layer | Technology | Notes |
|-------|-----------|-------|
| **Language** | Python 3.11+ | Minimum version |
| **UI** | Streamlit | Web interface + mic recording |
| **Transcription** | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | int8 quantized, CPU-only, `base`/`small` model |
| **LLM Inference** | [llama-cpp-python](https://github.com/abetlen/llama-cpp-python) | CPU-only GGUF runtime |
| **LLM Model** | Phi-3-mini-4k-instruct Q4_K_M | ~2.3 GB GGUF, fast on CPU |
| **Database** | SQLite (built-in `sqlite3`) | Local file: `voiceledger.db` |
| **Audio I/O** | pydub · soundfile · st-audiorec | Upload + mic recording |
| **Package Manager** | [uv](https://github.com/astral-sh/uv) | Fast Python package manager |
| **License** | GNU GPL v3 | Strong copyleft |

---

## Structured Output Schema

Every processed audio file produces a record conforming to this schema:

```json
{
  "meeting_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2026-06-28T10:00:00+05:30",
  "duration_seconds": 3600,
  "audio_filename": "standup_2026-06-28.wav",
  "transcript": "Full raw transcription text...",
  "summary": "The team discussed the Q3 roadmap and aligned on priorities. Three blockers were identified and assigned owners. The release date was confirmed for July 15.",
  "speakers": ["Speaker 1", "Speaker 2", "Speaker 3"],
  "action_items": [
    {
      "owner": "Speaker 1",
      "task": "Draft the API contract for the new endpoint",
      "due": "2026-07-01"
    },
    {
      "owner": "Speaker 2",
      "task": "Set up the staging environment",
      "due": null
    }
  ],
  "decisions": [
    "Release date confirmed: July 15, 2026",
    "Python 3.11 will be the minimum supported version"
  ],
  "tags": ["roadmap", "release", "Q3", "api"]
}
```

---

## Running Locally

> ⚠️ **Phase 2** — Full setup instructions will be added here after the core pipeline is implemented.

### Prerequisites (to be detailed in Phase 2)

- Python 3.11+
- [`uv`](https://github.com/astral-sh/uv) installed
- ~3–5 GB disk space for models

### Quick Start (placeholder)

```bash
# 1. Clone the repository
git clone https://code.swecha.org/kartik.balla/voiceledger.git
cd voiceledger

# 2. Install dependencies via uv
uv sync

# 3. Download the Phi-3 Mini GGUF model (one-time, ~2.3 GB)
# Instructions in Phase 2

# 4. Run the app
uv run streamlit run app.py
```

> 💡 Once running, VoiceLedger works fully **offline** — disable Wi-Fi and it still works.

### Streamlit Cloud Deployment Note

When deployed to Streamlit Cloud (for Phase 2 submission URL compliance), the local models are unavailable. The app will detect this and display a graceful **"Offline Mode Only"** message, explaining that the full experience requires a local installation.

---

## Project Structure

```
Voice_Ledger/
├── app.py              # Streamlit entry point
├── transcriber.py      # faster-whisper wrapper
├── extractor.py        # llama-cpp-python wrapper (LLM extraction)
├── database.py         # SQLite handler
├── schema.py           # JSON schema definition (Pydantic)
├── pyproject.toml      # uv-compatible project config
├── .gitignore
├── README.md
├── SPEC.md             # Technical specification
├── ISSUES.md           # GitLab issues tracker (local copy)
├── WORK_PLAN.md        # Timeline and effort estimation
├── CONTRIBUTING.md     # Contribution guide
├── CHANGELOG.md        # Version history
└── LICENSE             # GNU GPL v3
```

---

## Design Principles

VoiceLedger is built on [Offline First](https://offlinefirst.org/) principles:

- **Local data first** — all data is written to `voiceledger.db` on your device
- **Sync later (or never)** — the database is yours; no forced cloud backup
- **Graceful degradation** — if a model is slow or unavailable, the app informs you without crashing
- **No silent failures** — every long operation shows a progress indicator

---

## Hackathon

**Event:** CPU-First AI Hackathon by [Swecha](https://swecha.org/)
**Date:** June 28, 2026
**Developer:** Kartik Balla (BITS Pilani) — Solo entry
**Category:** Offline-First AI Application

### Compliance Checklist

- [x] Fully offline — no network calls during inference
- [x] CPU-only — no GPU/CUDA dependency
- [x] FOSS license — GNU GPL v3
- [x] No external AI APIs
- [x] Structured output — defined JSON schema + SQLite persistence
- [x] Graceful failure — progress indicators, no silent hangs

---

## License

Copyright (C) 2026 Kartik Balla

This program is free software: you can redistribute it and/or modify it under
the terms of the GNU General Public License as published by the Free Software
Foundation, either version 3 of the License, or (at your option) any later version.

See [LICENSE](LICENSE) for the full license text.
