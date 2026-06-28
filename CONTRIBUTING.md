# Contributing to VoiceLedger

Thank you for your interest in contributing to VoiceLedger — an offline-first,
CPU-optimized AI application built for the Swecha CPU-First AI Hackathon.

---

## Prerequisites

| Tool | Minimum Version | Notes |
|------|----------------|-------|
| Python | 3.11+ | Use `python --version` to check |
| uv | latest | Package manager — replaces pip |
| git | 2.40+ | Standard version control |

Install `uv` if not already installed:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

## Setup

```bash
# 1. Clone the repository
git clone https://code.swecha.org/kartik.balla/vocab_ledger.git
cd Voice_Ledger

# 2. Install all dependencies (including dev extras)
uv sync --all-extras

# 3. Download AI models (one-time, ~2.3 GB)
uv run python download_models.py

# 4. Install pre-commit hooks
uv run pre-commit install

# 5. Seed the demo database (optional — for Streamlit Cloud preview)
uv run python seed_db.py
```

---

## Running Locally

```bash
# Start the Streamlit app
uv run streamlit run app.py
```

The app runs fully offline. Wi-Fi may be turned off during local inference.

---

## Running Tests

```bash
# Run all pytest tests
uv run pytest tests/ -v

# Run a single test file
uv run pytest tests/test_database.py -v
```

All tests mock external AI model calls — no real GGUF or Whisper model needed.

---

## Code Style

| Tool | Purpose | Config |
|------|---------|--------|
| black | Code formatting | `pyproject.toml [tool.black]` |
| ruff | Linting | `pyproject.toml [tool.ruff]` |
| isort | Import sorting | `pyproject.toml [tool.isort]` (profile=black) |
| mypy | Type checking | `pyproject.toml [tool.mypy]` |

Run all checks locally before pushing:

```bash
uv run black .
uv run ruff check .
uv run isort .
uv run mypy --ignore-missing-imports app.py transcriber.py extractor.py database.py schema.py
```

---

## Commit Message Format

All commits **must** follow [Conventional Commits](https://www.conventionalcommits.org/):

```
type(scope): short description

[optional body]
```

**Types:** `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `ci`

**Examples:**
```
feat: implement faster-whisper transcription
fix: handle missing GGUF model path gracefully
docs: update README with Streamlit Cloud URL
test: add mock-based test for extractor fallback
ci: add isort check to .gitlab-ci.yml
```

---

## Branch Naming

| Pattern | When to use |
|---------|------------|
| `feat/description` | New features |
| `fix/description` | Bug fixes |
| `chore/description` | Maintenance (deps, config) |
| `docs/description` | Documentation only |
| `ci/description` | CI/CD changes |

Examples: `feat/mic-recording`, `fix/json-parse-retry`, `docs/add-screenshots`

---

## Adding a New Feature

1. **Branch** from `main`:
   ```bash
   git checkout -b feat/your-feature-name
   ```

2. **Implement** your feature with type hints and docstrings.

3. **Test** — add or update tests in `tests/`. All AI model calls must be mocked.

4. **Lint** — run black, ruff, isort, mypy before committing.

5. **Commit** using the semantic commit format above.

6. **Push** and open a Merge Request targeting `main`.

---

## Absolute Rules (Do Not Break)

1. **Never use `pip` directly** — always `uv add` or `uv sync`
2. **Never call cloud AI APIs** — all inference must be local and CPU-only
3. **Never commit model files** (`.gguf`, `.bin`) — they are git-ignored
4. **Never commit audio files** (`.wav`, `.mp3`, `.m4a`) — they are git-ignored
5. **Never fake CI checks** — every job must run a real command
6. **Always handle errors gracefully** — never let the app crash silently
7. **Always use type hints** in all Python function signatures

---

## License

By contributing, you agree that your contributions will be licensed under the
[GNU General Public License v3](LICENSE).
