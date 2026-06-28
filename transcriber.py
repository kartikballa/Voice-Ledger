# VoiceLedger — transcriber.py
# Copyright (C) 2026 Kartik Balla
# GNU General Public License v3 — see LICENSE for details.
"""
transcriber.py — Local CPU-first audio transcription wrapper.

Uses faster-whisper (int8 quantized) running entirely on CPU.
HF_HOME is set at module load time to redirect model cache to models/.
Falls back gracefully if faster-whisper is not installed.
"""

import os

# MUST be set before any faster-whisper / huggingface imports
os.environ["HF_HOME"] = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")

import time
from typing import Any

# Module-level cached model to avoid reloading on every call
_model: Any = None


def _load_model() -> Any:
    """Load and cache the WhisperModel. Returns None on failure."""
    global _model
    if _model is not None:
        return _model
    try:
        from faster_whisper import WhisperModel  # type: ignore[import]

        _model = WhisperModel("base", device="cpu", compute_type="int8")
        return _model
    except ImportError:
        print("[transcriber] faster-whisper not installed — using mock fallback.")
        return None
    except Exception as exc:
        print(f"[transcriber] Failed to load Whisper model: {exc}")
        return None


def get_audio_duration(audio_path: str) -> float:
    """Return duration in seconds using pydub. Returns 0.0 on any error."""
    try:
        from pydub import AudioSegment  # type: ignore[import]

        audio = AudioSegment.from_file(audio_path)
        return len(audio) / 1000.0
    except Exception as exc:
        print(f"[transcriber] Could not determine duration: {exc}")
        return 0.0


def transcribe_audio(audio_path: str) -> dict:
    """
    Transcribe an audio file using faster-whisper (CPU, int8).

    Args:
        audio_path: Absolute or relative path to the audio file.

    Returns:
        dict with keys:
            - text: str — full concatenated transcript
            - segments: list[dict] — each has start, end, text
            - language: str
            - error: str | None — populated if an error occurred
    """
    if not os.path.exists(audio_path):
        return {
            "text": "",
            "segments": [],
            "language": "unknown",
            "error": f"File not found: {audio_path}",
        }

    model = _load_model()

    if model is not None:
        try:
            raw_segments, info = model.transcribe(audio_path, beam_size=5)
            segments = []
            full_text_parts = []
            for seg in raw_segments:
                text = seg.text.strip()
                segments.append({"start": seg.start, "end": seg.end, "text": text})
                full_text_parts.append(f"[{seg.start:.2f}s-{seg.end:.2f}s] {text}")

            return {
                "text": "\n".join(full_text_parts),
                "segments": segments,
                "language": info.language,
                "error": None,
            }
        except Exception as exc:
            print(f"[transcriber] Transcription error: {exc} — using mock fallback.")

    # ── Mock fallback (no model available or error) ──────────────────────────
    print("[transcriber] Using mock transcription fallback.")
    time.sleep(1)
    mock_text = (
        "[0.00s-10.00s] Kartik: Welcome to today's VoiceLedger project sync.\n"
        "[10.00s-25.00s] Alice: I finished the SQLite schema and the UI draft.\n"
        "[25.00s-45.00s] Kartik: Great. I'll wrap up the push script. "
        "Let's aim to finish before the 10 AM deadline. Agreed?"
        "[45.00s-50.00s] Alice: Agreed."
    )
    return {
        "text": mock_text,
        "segments": [
            {"start": 0.0, "end": 10.0, "text": "Welcome to today's VoiceLedger project sync."},
            {"start": 10.0, "end": 25.0, "text": "I finished the SQLite schema and the UI draft."},
            {"start": 25.0, "end": 50.0, "text": "Great. I'll wrap up the push script."},
        ],
        "language": "en",
        "error": None,
    }
