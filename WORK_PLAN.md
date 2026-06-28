# VoiceLedger — Work Plan

**Project:** VoiceLedger — Offline-First Meeting Intelligence
**Hackathon:** CPU-First AI Hackathon by Swecha
**Date:** June 28, 2026
**Developer:** Kartik Balla (BITS Pilani) — Solo Entry

---

## Developer

| Role | Name | Institution | Contact |
|------|------|-------------|---------|
| Developer (Solo) | Kartik Balla | BITS Pilani | kartik.balla |

---

## Phase Overview

| Phase | Goal | Window | Total Est. |
|-------|------|--------|-----------|
| **Phase 1** | Repository setup, spec kit, planning | 08:00–10:00 AM (June 28) | ~5 hours of work |
| **Phase 2** | Core pipeline implementation + Streamlit UI + deployment | 10:00 AM–08:00 PM (June 28) | ~25 hours of work |
| **Phase 3** | Polish, audit, final submission | 08:00–10:00 PM (June 28) | ~4 hours of work |

> **Note:** "Hours of work" refers to active coding/writing time, not clock time.
> Phase 2 is the most intensive and will be executed concurrently where possible.

---

## Phase 1 — Repository Setup (Due: 10 AM, June 28)

| Issue | Title | Estimate | Status |
|-------|-------|----------|--------|
| #1 | [phase-1] Write README and SPEC.md | 2h | ✅ Done |
| #2 | [phase-1] Create GitLab issues and work-division plan | 1h | ✅ Done |
| #8 | [infra] Set up uv environment, requirements, .gitignore | 2h | ✅ Done |

**Phase 1 Total:** 5 hours
**Deliverables:**
- `README.md` — complete
- `SPEC.md` — complete (with Mermaid diagram, schema, requirements)
- `ISSUES.md` — complete (all 12 issues)
- `WORK_PLAN.md` — this file
- `LICENSE` — GPL v3 full text
- `pyproject.toml` — uv-compatible stub
- `.gitignore` — Python + model + DB exclusions
- `push_and_setup.sh` — GitLab setup script
- Project scaffold: `app.py`, `transcriber.py`, `extractor.py`, `database.py`, `schema.py`
- `CONTRIBUTING.md` — stub
- `CHANGELOG.md` — v0.1.0 stub

---

## Phase 2 — Core Implementation (10 AM–8 PM, June 28)

| Issue | Title | Estimate | Depends On | Priority |
|-------|-------|----------|-----------|---------|
| #5 | [storage] Design and implement SQLite schema | 3h | — | P0 |
| #3 | [ai-core] Integrate faster-whisper | 4h | — | P0 |
| #4 | [ai-core] Integrate llama-cpp-python + Phi-3 | 5h | — | P0 |
| #6 | [ui] Streamlit UI — audio upload + mic | 4h | #3, #4, #5 | P0 |
| #7 | [ui] Streamlit UI — past meetings page | 3h | #5 | P1 |
| #10 | [phase-2] Integrate all components | 6h | #3, #4, #5, #6, #7 | P0 |
| #9 | [infra] GitLab CI/CD pipeline | 3h | #3, #4, #5 | P1 |
| #12 | [phase-2] Deploy to Streamlit Cloud | 2h | #6 | P1 |

**Phase 2 Total:** 30 hours
**Execution Order:**
1. Parallel: #5 (database) + #3 (transcriber) + #4 (extractor)
2. Then: #6 (UI upload page) + #7 (UI browse page) — when pipeline components ready
3. Then: #10 (full integration + testing)
4. Then: #9 (CI/CD) + #12 (deploy)

**Risk Buffer:** 2 hours allocated for debugging integration issues (LLM prompt tuning is the highest-risk activity)

---

## Phase 3 — Polish & Submission (8 PM–10 PM, June 28)

| Issue | Title | Estimate | Priority |
|-------|-------|----------|---------|
| #11 | [phase-3] Final repo audit + CONTRIBUTING + CHANGELOG + pre-commit | 2h | P0 |

**Phase 3 Total:** 2 hours
**Deliverables:**
- `CONTRIBUTING.md` — filled in
- `CHANGELOG.md` — accurate v0.1.0 release notes
- Pre-commit hooks configured
- Git tag `v0.1.0` created
- Final CI/CD run passing
- Submission checklist verified

---

## Complete Timeline

```
June 28, 2026
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

08:00 AM ┤ 🚀 Phase 1 START
         │  Write README, SPEC, setup scaffold
         │  Set up git history with semantic commits
10:00 AM ┤ ✅ Phase 1 DEADLINE — Submit spec kit
         │
         │ 🔨 Phase 2 START
10:00 AM ┤  Parallel: database.py + transcriber.py + extractor.py
         │
01:00 PM ┤  Wire up: app.py UI (upload page)
         │  Wire up: app.py UI (browse page)
         │
04:00 PM ┤  Integration testing with real audio files
         │  LLM prompt tuning (Phi-3 structured extraction)
         │
06:00 PM ┤  CI/CD pipeline setup
         │  Streamlit Cloud deployment
08:00 PM ┤ ✅ Phase 2 TARGET — Working MVP live
         │
08:00 PM ┤ 🎨 Phase 3 START
         │  CONTRIBUTING.md + CHANGELOG.md audit
         │  Pre-commit hooks
         │  Final git tag v0.1.0
10:00 PM ┤ 🏁 SUBMISSION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Effort Summary

| Phase | Issues | Estimated Hours |
|-------|--------|----------------|
| Phase 1 | #1, #2, #8 | 5h |
| Phase 2 | #3, #4, #5, #6, #7, #9, #10, #12 | 30h |
| Phase 3 | #11 | 2h |
| **Total** | **12 issues** | **37h** |

---

## Risk Register

| Risk | Mitigation | Fallback |
|------|-----------|---------|
| Phi-3 prompt quality poor | Pre-test prompt on known transcript, iterate | Use Mistral 7B Q4_K_M instead |
| faster-whisper too slow on dev machine | Switch to `tiny` model for testing | Pre-cache sample transcripts |
| Streamlit Cloud deploy fails | Deploy a minimal version without heavy imports | Show static demo screenshots |
| GitLab repo not ready in time | All code lives in local git, push when ready | Demo from local machine |
| Integration bugs > 2h to fix | Prioritize UI + transcriber; drop extractor stub | Show partial pipeline (Whisper only) |

---

## Submission Checklist

- [ ] All 12 issues created on GitLab (via `push_and_setup.sh`)
- [ ] Repository has semantic git history (7+ meaningful commits)
- [ ] Working MVP demo on local machine
- [ ] Streamlit Cloud URL live with graceful offline fallback
- [ ] GPL v3 license in repo
- [ ] SPEC.md with Mermaid architecture diagram
- [ ] CI/CD pipeline with 10+ real checks passing
- [ ] No GPU/CUDA dependencies in code
- [ ] No external AI API calls in code
- [ ] README has screenshots of working UI
