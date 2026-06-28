# VoiceLedger — tests/test_transcriber.py
# Copyright (C) 2026 Kartik Balla
# GNU General Public License v3 — see LICENSE for details.
"""
Unit tests for transcriber.py.

All faster-whisper model calls are mocked — no real model files needed.
"""

import os
import sys
import tempfile
from unittest.mock import MagicMock, patch

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import transcriber


class TestTranscribeAudio:
    """Tests for transcribe_audio()."""

    def test_returns_dict(self) -> None:
        """transcribe_audio() must always return a dict."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(b"\x00" * 100)  # dummy audio bytes
            tmp_path = f.name

        try:
            # Mock WhisperModel so we don't need a real model
            mock_segment = MagicMock()
            mock_segment.start = 0.0
            mock_segment.end = 5.0
            mock_segment.text = "Hello world"

            mock_info = MagicMock()
            mock_info.duration = 5.0
            mock_info.language = "en"

            mock_model = MagicMock()
            mock_model.transcribe.return_value = ([mock_segment], mock_info)

            # Reset module-level cache
            transcriber._model = None

            with patch("transcriber.WhisperModel", return_value=mock_model, create=True):
                # Force the import path used inside transcriber
                with patch.dict(
                    "sys.modules", {"faster_whisper": MagicMock(WhisperModel=mock_model)}
                ):
                    transcriber._model = mock_model
                    result = transcriber.transcribe_audio(tmp_path)

            assert isinstance(result, dict), "Result must be a dict"
            assert "text" in result
            assert "segments" in result
            assert "language" in result
        finally:
            os.unlink(tmp_path)
            transcriber._model = None  # reset cache

    def test_missing_file_returns_error_dict(self) -> None:
        """transcribe_audio() must not raise on a missing file — return error dict."""
        transcriber._model = None
        result = transcriber.transcribe_audio("/nonexistent/path/audio.wav")
        assert isinstance(result, dict)
        assert result.get("error") is not None
        assert result["text"] == ""

    def test_fallback_when_model_unavailable(self) -> None:
        """Without a real model, should return the mock fallback transcript."""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            f.write(b"\x00" * 100)
            tmp_path = f.name

        try:
            transcriber._model = None
            # Make _load_model return None (simulate missing dependency)
            with patch.object(transcriber, "_load_model", return_value=None):
                result = transcriber.transcribe_audio(tmp_path)
            assert isinstance(result, dict)
            assert "text" in result
            assert len(result["text"]) > 0
        finally:
            os.unlink(tmp_path)
            transcriber._model = None


class TestGetAudioDuration:
    """Tests for get_audio_duration()."""

    def test_returns_float_on_error(self) -> None:
        """get_audio_duration() must return 0.0 for an invalid path."""
        result = transcriber.get_audio_duration("/nonexistent/file.wav")
        assert isinstance(result, float)
        assert result == 0.0
