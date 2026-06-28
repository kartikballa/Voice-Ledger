$PAT = "glpat-nN_-N_KvO9E0WwUzXQwqXW86MQp1OjI3bXAK.01.101bzmdjr"
$PROJ = 70689
$headers = @{
    "PRIVATE-TOKEN" = $PAT
    "Content-Type" = "application/json"
}

$issues = @(
    @{
        title = "[phase-1] Write README and SPEC.md"
        labels = "phase-1,documentation"
        description = "Create foundational docs: README.md (overview, tech stack, schema, run instructions) and SPEC.md (Mermaid architecture, SQLite tables, risks, mitigations). Estimate: 2h. Due: June 28, 2026."
    },
    @{
        title = "[phase-1] Create GitLab issues and work-division plan"
        labels = "phase-1,planning"
        description = "Create all 12 GitLab issues via REST API (push_and_setup.sh) and document solo work plan in WORK_PLAN.md. Estimate: 1h. Due: June 28, 2026."
    },
    @{
        title = "[ai-core] Integrate faster-whisper for local audio transcription"
        labels = "ai-core"
        description = "Implement transcriber.py using faster-whisper base model (int8, CPU). transcribe_audio() returns text, segments, language. Mock fallback when model unavailable. Estimate: 4h. Due: June 28, 2026."
    },
    @{
        title = "[ai-core] Integrate llama-cpp-python with Phi-3 GGUF for extraction"
        labels = "ai-core"
        description = "Implement extractor.py: load Phi-3-mini Q4_K_M GGUF via llama-cpp-python, extract JSON structure with retry and empty-structure fallback. Estimate: 5h. Due: June 28, 2026."
    },
    @{
        title = "[storage] Design and implement SQLite schema"
        labels = "storage"
        description = "Implement database.py: five-table schema (meetings, speakers, action_items, decisions, tags), init_db, save_meeting, get_meeting, get_all_meetings, search_meetings with LIKE search. Estimate: 3h. Due: June 28, 2026."
    },
    @{
        title = "[ui] Build Streamlit UI -- audio upload and mic input page"
        labels = "ui"
        description = "New Meeting page in app.py: file uploader (mp3/wav/m4a), st-audiorec mic, full pipeline trigger, IS_CLOUD detection, offline-only banner on cloud. Estimate: 4h. Due: June 28, 2026."
    },
    @{
        title = "[ui] Build Streamlit UI -- past meetings search/browse page"
        labels = "ui"
        description = "Past Meetings page: list all meetings ordered by timestamp DESC, keyword search, expandable details (transcript, action items, decisions), JSON export download button. Estimate: 3h. Due: June 28, 2026."
    },
    @{
        title = "[infra] Set up uv environment, pyproject.toml, .gitignore"
        labels = "infra"
        description = "Configure pyproject.toml with all runtime and dev dependencies. Tool configs: black, ruff, isort (profile=black), mypy (ignore_missing_imports). Update .gitignore. Estimate: 2h. Due: June 28, 2026."
    },
    @{
        title = "[infra] Set up GitLab CI/CD pipeline with 10 real checks"
        labels = "infra"
        description = "Create .gitlab-ci.yml: 10 real checks: black, ruff, isort, mypy, bandit, safety scan, pytest, changelog-check, contributing-check, license-check. No fake jobs. Estimate: 3h. Due: June 28, 2026."
    },
    @{
        title = "[phase-2] Integrate all components into working MVP"
        labels = "phase-2"
        description = "Wire app.py -> transcriber.py -> extractor.py -> database.py. Test with real audio files of varying lengths. Verify schema compliance and SQLite record correctness. Estimate: 6h. Due: June 28, 2026."
    },
    @{
        title = "[phase-3] Final repo audit -- CONTRIBUTING, CHANGELOG, pre-commit hooks"
        labels = "phase-3"
        description = "Complete CONTRIBUTING.md, update CHANGELOG.md with v0.1.0 release notes, configure .pre-commit-config.yaml, verify GPL headers, tag v0.1.0. Estimate: 2h. Due: June 28, 2026."
    },
    @{
        title = "[phase-2] Deploy to Streamlit Cloud with offline fallback message"
        labels = "phase-2"
        description = "Deploy to Streamlit Cloud. Detect IS_CLOUD via STREAMLIT_SHARING_MODE env. Show offline-only banner. Seed voiceledger.db for cloud demo. Estimate: 2h. Due: June 28, 2026."
    }
)

$n = 1
foreach ($issue in $issues) {
    $body = $issue | ConvertTo-Json
    try {
        Invoke-RestMethod -Method POST -Uri "https://code.swecha.org/api/v4/projects/$PROJ/issues" -Headers $headers -Body $body | Out-Null
        Write-Host "OK issue ${n}: $($issue.title)"
    } catch {
        Write-Host "FAIL issue ${n}: $_"
    }
    $n++
}

Write-Host "Done. All issues attempted."
