# VoiceLedger — GitLab Issues (Local Copy)

> **Note:** This file is a local staging record. All issues below will be created
> on the GitLab repository via `push_and_setup.sh` once the repo URL and PAT are provided.
>
> Repository: `https://code.swecha.org/kartik.balla/voiceledger` (pending)
> Project ID: TBD

---

## Issue List

---

### Issue 1

**Title:** [phase-1] Write README and SPEC.md
**Label:** `phase-1`, `documentation`
**Estimate:** 2 hours
**Due:** June 28, 2026

**Description:**
Create the foundational documentation for the VoiceLedger project:
- `README.md`: Project overview, tech stack, JSON schema, app flow, how to run locally, license info
- `SPEC.md`: Full technical specification including functional requirements, non-functional requirements (offline-first, CPU-only, latency targets), Mermaid architecture diagram, SQLite table definitions, component breakdown, known risks, and MVP scope

Both files should be thorough enough for a judge to understand the project without any prior context.

**Acceptance Criteria:**
- [ ] README.md covers all sections listed in the project spec
- [ ] SPEC.md includes Mermaid architecture diagram
- [ ] SPEC.md includes all 5 SQLite table definitions
- [ ] SPEC.md includes risks + mitigations table
- [ ] Both files committed with semantic commit message

---

### Issue 2

**Title:** [phase-1] Create GitLab issues and work-division plan
**Label:** `phase-1`, `planning`
**Estimate:** 1 hour
**Due:** June 28, 2026

**Description:**
Create all project issues on GitLab using the REST API (via `push_and_setup.sh`), and document the solo work plan in `WORK_PLAN.md`.

Tasks:
- Write `ISSUES.md` with all 12 issues formatted for API creation
- Write `WORK_PLAN.md` with timeline across Phase 1 / 2 / 3
- Write `push_and_setup.sh` to automate issue creation via GitLab REST API
- Verify all issues have correct labels (`phase-1`, `ai-core`, `storage`, `ui`, `infra`, `phase-2`, `phase-3`)

**Acceptance Criteria:**
- [ ] All 12 issues defined in ISSUES.md
- [ ] push_and_setup.sh creates issues via `POST /api/v4/projects/:id/issues`
- [ ] WORK_PLAN.md has realistic hour estimates per issue
- [ ] All files committed with semantic commit message

---

### Issue 3

**Title:** [ai-core] Integrate faster-whisper for local audio transcription
**Label:** `ai-core`, `transcription`
**Estimate:** 4 hours
**Due:** June 28, 2026

**Description:**
Implement `transcriber.py` — the faster-whisper wrapper for local CPU transcription.

Requirements:
- Use `faster-whisper` with `WhisperModel("base", device="cpu", compute_type="int8")`
- Accept audio file path or bytes as input
- Return raw transcript text + list of `(start, end, text)` segment tuples
- Implement filler word normalization (um, uh, like, you know, etc.)
- Display transcription progress in Streamlit via `st.progress`
- Handle `FileNotFoundError` and unsupported format errors gracefully
- Pre-process audio to 16kHz mono WAV using `pydub` before passing to Whisper

**Acceptance Criteria:**
- [ ] `transcriber.py` runs without GPU/CUDA imports
- [ ] Transcribes a 1-minute WAV file in < 45 seconds on CPU
- [ ] Returns structured segment list with timestamps
- [ ] Filler word normalization working
- [ ] Unit test with sample audio (if time permits)

---

### Issue 4

**Title:** [ai-core] Integrate llama-cpp-python with Phi-3 GGUF for structured extraction
**Label:** `ai-core`, `llm`
**Estimate:** 5 hours
**Due:** June 28, 2026

**Description:**
Implement `extractor.py` — the LLM wrapper that takes a transcript and produces structured JSON.

Requirements:
- Use `llama-cpp-python` with `Llama(model_path=..., n_gpu_layers=0, n_ctx=4096)`
- Model: Phi-3-mini-4k-instruct Q4_K_M GGUF (~2.3 GB)
- Build a prompt that includes the full transcript and instructs the LLM to output valid JSON
- Parse the LLM response to extract the JSON block (handle markdown code fences)
- Validate output against the `MeetingRecord` JSON schema in `schema.py`
- Retry on validation failure (max 2 retries) with a corrective prompt
- Fallback: if all retries fail, return a partial record with only the transcript

**Acceptance Criteria:**
- [ ] `extractor.py` loads model without GPU layers
- [ ] Produces valid JSON for a sample 500-word transcript
- [ ] Schema validation working via `jsonschema` or `pydantic`
- [ ] Retry logic implemented and tested
- [ ] Partial record fallback working

---

### Issue 5

**Title:** [storage] Design and implement SQLite schema
**Label:** `storage`, `database`
**Estimate:** 3 hours
**Due:** June 28, 2026

**Description:**
Implement `database.py` — the SQLite handler for all VoiceLedger data operations.

Requirements:
- Initialize all 5 tables on first run: `meetings`, `speakers`, `action_items`, `decisions`, `tags`
- Implement FTS5 virtual table for full-text search across transcript + summary
- Create auto-sync triggers for the FTS index
- Implement `insert_meeting(record: dict) -> bool` with transaction safety
- Implement `search_meetings(query: str) -> list[dict]` using FTS5
- Implement `get_meeting(meeting_id: str) -> dict`
- Implement `list_meetings(limit: int, offset: int) -> list[dict]`
- Implement `export_meeting_json(meeting_id: str) -> str`

**Acceptance Criteria:**
- [ ] All 5 tables created correctly on first launch
- [ ] FTS5 search returns relevant results for keyword queries
- [ ] Insert is transactional (all-or-nothing across tables)
- [ ] All CRUD functions tested with sample data
- [ ] Thread-safe with `threading.Lock`

---

### Issue 6

**Title:** [ui] Build Streamlit UI — audio upload + mic input
**Label:** `ui`, `frontend`
**Estimate:** 4 hours
**Due:** June 28, 2026

**Description:**
Build the primary recording/upload page in `app.py`.

Requirements:
- Page title: "VoiceLedger — Record & Analyze"
- File uploader: accepts mp3, wav, m4a; shows filename + estimated duration
- Microphone recorder: uses `st-audiorec`; shows waveform after recording
- "Analyze" button triggers the full pipeline: Ingestion → Transcription → Extraction → Storage
- Real-time progress: `st.status` blocks for each stage
- On success: show summary card (summary, speakers, action items, decisions)
- On failure: show error with fallback option to save raw transcript only
- Cloud-mode detection: if model files absent, show "Offline Mode Only" banner

**Acceptance Criteria:**
- [ ] File upload and mic recording both functional
- [ ] Pipeline progress visible in UI
- [ ] Results displayed in a structured, readable card
- [ ] Error states handled gracefully
- [ ] Cloud mode banner shown when models not found

---

### Issue 7

**Title:** [ui] Build Streamlit UI — past meetings search/browse page
**Label:** `ui`, `frontend`
**Estimate:** 3 hours
**Due:** June 28, 2026

**Description:**
Build the "Past Meetings" page in `app.py`.

Requirements:
- List all meetings ordered by `timestamp DESC`
- Each meeting shown as a card: date, filename, summary snippet, tags
- Keyword search bar using SQLite FTS5 backend
- Click to expand: full transcript, action items, decisions, speakers
- "Export JSON" button per meeting record
- "Delete" button per meeting (with confirmation)
- Pagination: 10 records per page

**Acceptance Criteria:**
- [ ] All stored meetings listed correctly
- [ ] Keyword search returns relevant results
- [ ] Expanded view shows all structured fields
- [ ] JSON export downloads the correct record
- [ ] Pagination working for > 10 records

---

### Issue 8

**Title:** [infra] Set up uv environment, requirements, .gitignore
**Label:** `infra`, `setup`
**Estimate:** 2 hours
**Due:** June 28, 2026

**Description:**
Set up the Python project environment using `uv`.

Requirements:
- Create `pyproject.toml` compatible with `uv` (PEP 517/518)
- Define all direct dependencies with pinned minimum versions:
  - `streamlit >= 1.35`
  - `faster-whisper >= 1.0`
  - `llama-cpp-python >= 0.2.80`
  - `pydub >= 0.25`
  - `soundfile >= 0.12`
  - `st-audiorec >= 0.1`
  - `jsonschema >= 4.21`
  - `pydantic >= 2.7`
- Create `.gitignore` excluding: `*.gguf`, `*.db`, `audio/`, `__pycache__/`, `.venv/`, `*.pyc`
- Verify `uv sync` works from scratch
- Document setup steps in README

**Acceptance Criteria:**
- [ ] `uv sync` completes without errors
- [ ] `uv run streamlit run app.py` launches the app
- [ ] `.gitignore` correctly excludes model files and database
- [ ] No large files committed to git

---

### Issue 9

**Title:** [infra] Set up GitLab CI/CD pipeline with 10+ real checks
**Label:** `infra`, `ci-cd`
**Estimate:** 3 hours
**Due:** June 28, 2026

**Description:**
Create `.gitlab-ci.yml` with a meaningful CI/CD pipeline.

Pipeline stages and checks (minimum 10):
1. `lint:ruff` — Python linting with ruff
2. `lint:mypy` — Type checking with mypy
3. `format:check` — Check formatting with ruff format --check
4. `security:bandit` — Security scan with bandit
5. `test:schema` — Unit test: JSON schema validation logic
6. `test:database` — Unit test: SQLite insert + FTS search
7. `test:transcriber` — Unit test: mock faster-whisper, check output shape
8. `test:extractor` — Unit test: mock LLM, check schema validation + retry logic
9. `test:fallback` — Integration test: verify partial record saved on LLM failure
10. `docs:check` — Verify README.md and SPEC.md exist and are non-empty
11. `license:check` — Verify GPL v3 header in all .py files
12. `size:check` — Fail if any committed file > 50 MB (guard against accidental model commit)

**Acceptance Criteria:**
- [ ] `.gitlab-ci.yml` has all 12 jobs defined
- [ ] Pipeline passes on a clean `uv sync` environment
- [ ] All tests are real, not trivially passing
- [ ] Pipeline runs in < 5 minutes

---

### Issue 10

**Title:** [phase-2] Integrate all components into working MVP
**Label:** `phase-2`, `integration`
**Estimate:** 6 hours
**Due:** June 28, 2026

**Description:**
Wire together all components into a functional end-to-end pipeline.

Tasks:
- Connect `app.py` → `transcriber.py` → `extractor.py` → `database.py`
- Test with at least 3 real audio files of varying length (30s, 5min, 30min)
- Verify structured output matches JSON schema for all test inputs
- Tune prompt for Phi-3 to minimize hallucinations on structured fields
- Verify SQLite records are correct after each run
- Fix any integration-level bugs found during testing
- Capture screenshots of the working UI for README

**Acceptance Criteria:**
- [ ] Full pipeline runs end-to-end on a real audio file
- [ ] Output JSON validates against `MeetingRecord` schema
- [ ] Records visible in "Past Meetings" page after processing
- [ ] No unhandled exceptions during normal operation
- [ ] Tested on audio files of 3 different lengths

---

### Issue 11

**Title:** [phase-3] Final repo audit — README, CONTRIBUTING, CHANGELOG, pre-commit hooks
**Label:** `phase-3`, `quality`
**Estimate:** 2 hours
**Due:** June 28, 2026

**Description:**
Polish the repository to production quality before final submission.

Tasks:
- Fill in CONTRIBUTING.md with contribution guidelines, code style, PR process
- Update CHANGELOG.md with accurate v0.1.0 release notes
- Add pre-commit hooks: ruff, mypy, trailing whitespace, end-of-file fixer
- Final README audit: ensure all instructions are accurate and tested
- Add screenshots of the working UI to README
- Verify GPL v3 headers in all Python files
- Run full CI/CD pipeline and confirm all 12 checks pass
- Tag the final commit as `v0.1.0`

**Acceptance Criteria:**
- [ ] CONTRIBUTING.md complete and accurate
- [ ] CHANGELOG.md has accurate v0.1.0 entry
- [ ] Pre-commit hooks configured and passing
- [ ] README has working screenshots
- [ ] All Python files have GPL v3 header
- [ ] Git tag `v0.1.0` created

---

### Issue 12

**Title:** [phase-2] Deploy to Streamlit Cloud with graceful offline fallback message
**Label:** `phase-2`, `deployment`
**Estimate:** 2 hours
**Due:** June 28, 2026

**Description:**
Deploy VoiceLedger to Streamlit Cloud for the Phase 2 live URL requirement.

Tasks:
- Create Streamlit Cloud account / connect GitLab repo
- Configure `requirements.txt` (or `packages.txt`) for Streamlit Cloud without llama-cpp-python and faster-whisper (too large)
- Implement cloud-mode detection in `app.py`:
  - Check if model GGUF files exist at configured paths
  - If not found: display "⚠️ Offline Mode Only" banner with installation instructions
  - Disable "Analyze" button in cloud mode
  - Show sample output JSON to demonstrate the schema
- Test that the cloud deployment does not crash on import
- Document the live URL in README

**Acceptance Criteria:**
- [ ] App accessible at a public Streamlit Cloud URL
- [ ] "Offline Mode Only" banner shown in cloud mode
- [ ] No crashes or unhandled exceptions in cloud mode
- [ ] Sample output JSON displayed in cloud mode
- [ ] Live URL added to README and submitted to hackathon judges

---

## Summary Table

| # | Title | Label | Estimate | Phase |
|---|-------|-------|----------|-------|
| 1 | Write README and SPEC.md | phase-1, documentation | 2h | Phase 1 |
| 2 | Create GitLab issues and work-division plan | phase-1, planning | 1h | Phase 1 |
| 3 | Integrate faster-whisper | ai-core, transcription | 4h | Phase 2 |
| 4 | Integrate llama-cpp-python + Phi-3 | ai-core, llm | 5h | Phase 2 |
| 5 | Design and implement SQLite schema | storage, database | 3h | Phase 2 |
| 6 | Streamlit UI — audio upload + mic | ui, frontend | 4h | Phase 2 |
| 7 | Streamlit UI — past meetings page | ui, frontend | 3h | Phase 2 |
| 8 | Set up uv environment + .gitignore | infra, setup | 2h | Phase 1 |
| 9 | GitLab CI/CD pipeline (10+ checks) | infra, ci-cd | 3h | Phase 2 |
| 10 | Integrate all components into MVP | phase-2, integration | 6h | Phase 2 |
| 11 | Final repo audit + pre-commit hooks | phase-3, quality | 2h | Phase 3 |
| 12 | Deploy to Streamlit Cloud | phase-2, deployment | 2h | Phase 2 |
| | **TOTAL** | | **37h** | |
