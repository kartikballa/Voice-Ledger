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

## Quick Start for Judges

> **⚠️ Cloud Preview vs. Full Offline App**
>
> The live Streamlit Cloud URL (Phase 2 requirement) is **strictly a Frontend Preview / UI Audit tool** — it lets reviewers inspect the interface, layout, and user flow. It does **not** run AI inference.
>
> **Why?** Streamlit Cloud's build containers lack the C++ toolchains (CMake, GCC, etc.) needed to compile `llama-cpp-python` from source, and their shared CPU resources are insufficient for running a 2.3 GB local LLM. So the cloud deployment deliberately runs a lightweight fallback mode with those heavy AI dependencies disabled.
>
> **The real VoiceLedger** — the core, fully offline-first AI pipeline (`faster-whisper` transcription + Phi-3 LLM structured extraction via `llama-cpp-python`) — is engineered to run **100% locally on a standard laptop CPU**, completely disconnected from the internet after a one-time model download. Follow the local install steps below to experience it in full.
>
> [Jump to local setup](#step-by-step-setup) · [Learn about the offline architecture](#deployment--offline-behavior)

### What does it do?

Meetings, lectures, and voice memos are full of useful information — but the moment the audio ends, most of it is forgotten. VoiceLedger lets you upload any audio recording and get back a structured, written record: a summary, who said what, action items, and decisions. Everything runs **entirely on your own computer** with no internet, no cloud services, and no GPU required.

### How it works (in plain steps)

1. You upload an audio file (or record straight from your microphone).
2. VoiceLedger transcribes the speech into text using a local AI model.
3. A second AI model reads the transcript and pulls out the key points: summary, speakers, action items, and decisions.
4. All of this is saved into a local database file on your computer so you can browse it later.
5. That's it — no signup, no cloud, no upload to a third party.

### Prerequisites (check these first)

| Item | How to check | How to install if missing |
|------|-------------|--------------------------|
| **Python 3.11 or higher** | Open a terminal and run `python --version` | Download from [python.org](https://python.org) |
| **uv** (fast package manager) | Run `uv --version` | Run `pip install uv`, or see [astral.sh/uv](https://astral.sh/uv) |
| **Git** | Run `git --version` | Download from [git-scm.com](https://git-scm.com) |
| **~5 GB free disk space** | — | The models need about 4.5 GB |

> If a command gives `"command not found"`, you don't have it installed yet.

### Step-by-step setup

**Step 1 — Open a terminal**

On Windows, open **PowerShell**. On macOS, open **Terminal**. On Linux, open your terminal emulator.

**Step 2 — Go to where you want the project**

```bash
cd ~/Desktop
```
(This places it on your Desktop — change the path if you prefer another folder.)

**Step 3 — Clone the repository**

```bash
git clone https://code.swecha.org/kartik.balla/vocab_ledger.git
cd vocab_ledger
```

**Step 4 — Install dependencies**

```bash
uv sync
```
This downloads and installs all the Python libraries VoiceLedger needs. It may take 1–2 minutes the first time.

**Step 5 — Download the AI models (one time only)**

```bash
uv run python download_models.py
```

- This downloads two AI models (total ~4.5 GB).
- **You need internet for this step.** After it finishes, you can disconnect from the internet and VoiceLedger will still work.
- It takes roughly 2–5 minutes depending on your connection speed.
- A progress bar shows each download.
- If the terminal looks stuck, wait — the models are large.

**Step 6 — Run the app**

```bash
uv run streamlit run app.py
```

After a few seconds, a browser tab will open automatically at `http://localhost:8501`. You should see the VoiceLedger interface.

### How to test it

1. In the app, you'll see a file upload area and microphone controls.
2. **Upload a file:** Use the `samples/` folder inside the project — try `samples/meeting_sample.wav` if it exists, or any `.mp3`/`.wav`/`.m4a` file you have.
3. **Or record live:** Click the microphone button, allow browser access, and record a short message.
4. Click **Process** (or the equivalent button in the UI).
5. The app will show a progress bar while transcribing and extracting. This takes about 30–60 seconds for a 1-minute audio clip.
6. When it finishes, you'll see the transcript, summary, speakers, action items, and decisions on screen.

### How to prove it's offline-first

1. Complete **Step 5** (download models) above.
2. Turn off your Wi-Fi / disconnect from the internet.
3. Run the app again: `uv run streamlit run app.py`
4. Upload a file and process it — everything works without any internet connection.

### Common problems

| What you see | What's wrong | How to fix |
|-------------|--------------|-----------|
| `command not found: uv` | uv is not installed | Run `pip install uv` |
| `Python 3.10` or lower | Python version too old | Install Python 3.11+ from python.org |
| `Model file not found` | Models haven't been downloaded yet | Run `uv run python download_models.py` and wait for it to finish |
| `port 8501 already in use` | Another Streamlit is still running | Close the old browser tab and press `Ctrl+C` in the old terminal, then run the command again |
| App opens but transcription is very slow | CPU-only mode on a low-power machine | This is expected — the AI models are optimized for CPU but a 10-minute file may take 5–10 minutes to transcribe |
| `No module named ...` | `uv sync` didn't finish properly | Run `uv sync` again |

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

### Prerequisites

- Python 3.11+
- [`uv`](https://github.com/astral-sh/uv) installed
- ~3–5 GB disk space for models
- Git

### Setup

```bash
# 1. Clone the repository
git clone https://code.swecha.org/kartik.balla/voiceledger.git
cd voiceledger

# 2. Install dependencies via uv
uv sync

# 3. Download AI models (one-time, ~2.3 GB)
uv run python download_models.py

# 4. Run the app
uv run streamlit run app.py
```

> 💡 Once running, VoiceLedger works fully **offline** — disable Wi-Fi and it still works.

### Running Tests

```bash
uv run pytest tests/ -v
```

## Deployment & Offline Behavior

VoiceLedger is deployed at: **[https://voice-ledger-8sskwqyx9ngz3s3blnqyre.streamlit.app/](https://voice-ledger-8sskwqyx9ngz3s3blnqyre.streamlit.app/)** *(Frontend Preview / UI Audit only)*

**Why the cloud version runs a fallback mode:**

This hosted deployment exists to satisfy the Phase 2 "live URL" requirement and let reviewers preview the interface, layout, and user flow. However, it deliberately disables the heavy AI dependencies (`llama-cpp-python`, `faster-whisper`, `pydub`, `soundfile`) and runs a lightweight fallback. This is because Streamlit Cloud's ephemeral build containers lack the C/C++ compilers (CMake, GCC, etc.) needed to compile `llama-cpp-python` from source, and its shared CPU resources are insufficient for running a quantized 2.3 GB local LLM at any reasonable speed. The `requirements.txt` file used for deployment therefore contains only `streamlit` and `audio-recorder-streamlit`, skipping all native-code packages entirely.

**How "offline" is actually satisfied:**

VoiceLedger is an **offline-first native application**, not a PWA. The entire AI pipeline — transcription (`faster-whisper`, CPU-optimized ONNX/CTranslate2), LLM extraction (`llama-cpp-python` + Phi-3 GGUF Q4_K_M), and database persistence (SQLite) — runs 100% on the user's local machine. After a one-time model download (~4.5 GB total), inference works with **zero network connectivity** (Wi-Fi disabled, ethernet unplugged). This is demonstrated in the local demo above. Browser-based PWA caching is impractical at this model scale (~2.3 GB for the LLM alone), but the installed-native approach satisfies the offline-first mandate more completely, as all data stays on-device and no browser sandbox constraints apply.

**To experience full offline functionality:**

Follow the [Running Locally](#running-locally) instructions above. Once models are downloaded, disconnect from the internet entirely and the app will continue to function normally.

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
