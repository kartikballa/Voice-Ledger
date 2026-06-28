# Contributing to VoiceLedger

First off, thank you for considering contributing to VoiceLedger! As an offline-first, CPU-optimized application built during the Swecha CPU-First AI Hackathon, we hold high standards for performance, code cleanliness, and strict adherence to open-source copyleft licenses.

## Code of Conduct

By participating in this project, you agree to maintain a respectful, welcoming, and inclusive environment.

## License

This project is licensed under the **GNU GPL v3**. By contributing, you agree that your contributions will be licensed under the same copyleft terms.

## Development Workflow

1. **Package Management**: We use `uv` for lightning-fast virtual environment creation and package management. Do NOT run `pip install` directly. Use `uv pip install -e .` or `uv run`.
2. **Offline-First Rule**: Ensure that any new library or dependency does NOT call external web endpoints during runtime. The app must work fully in Wi-Fi off mode.
3. **CPU-First Rule**: Any added local models must support CPU-only inference, utilizing quantization (such as GGUF or int8).

## Submitting Pull Requests

- Commit messages should follow semantic conventions (e.g. `feat: add mic support`, `fix: fix sqlite constraint`).
- Ensure all tests pass.
- Maintain formatting with black/isort if applicable.
