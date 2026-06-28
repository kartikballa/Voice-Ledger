# VoiceLedger — tests/test_extractor.py
# Copyright (C) 2026 Kartik Balla
# GNU General Public License v3 — see LICENSE for details.
"""
Unit tests for extractor.py.

All llama-cpp-python (Llama) calls are mocked — no real GGUF files needed.
"""

import json
import os
import sys
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import extractor

SAMPLE_TRANSCRIPT = (
    "Kartik: Today we agreed to use SQLite for storage. "
    "Alice will finish the UI by tomorrow. "
    "We decided to submit before lunch."
)

VALID_LLM_RESPONSE = json.dumps(
    {
        "summary": "The team agreed on SQLite for storage and set a submission deadline.",
        "speakers": ["Kartik", "Alice"],
        "action_items": [
            {"owner": "Alice", "task": "Finish the UI", "due": "tomorrow"}
        ],
        "decisions": ["Use SQLite for storage", "Submit before lunch"],
        "tags": ["sqlite", "ui", "deadline"],
    }
)


class TestExtractStructure:
    """Tests for extract_structure()."""

    def test_returns_dict_with_valid_llm_response(self) -> None:
        """extract_structure() should parse valid JSON from LLM correctly."""
        extractor._llm = None

        mock_llm_instance = MagicMock()
        mock_llm_instance.return_value = {
            "choices": [{"text": VALID_LLM_RESPONSE}]
        }

        with patch("os.path.exists", return_value=True):
            with patch.object(extractor, "load_model", return_value=mock_llm_instance):
                extractor._llm = mock_llm_instance
                result = extractor.extract_structure(SAMPLE_TRANSCRIPT)

        assert isinstance(result, dict)
        assert "summary" in result
        assert "speakers" in result
        assert isinstance(result["speakers"], list)

    def test_handles_bad_json_with_fallback(self) -> None:
        """extract_structure() must not raise when LLM returns garbage JSON."""
        extractor._llm = None

        mock_llm_instance = MagicMock()
        # First call returns garbage, second also returns garbage (retry)
        mock_llm_instance.return_value = {"choices": [{"text": "NOT VALID JSON !!!"}]}

        with patch("os.path.exists", return_value=True):
            with patch.object(extractor, "load_model", return_value=mock_llm_instance):
                extractor._llm = mock_llm_instance
                result = extractor.extract_structure(SAMPLE_TRANSCRIPT)

        assert isinstance(result, dict), "Must return a dict even on parse failure"
        assert result.get("extraction_failed") is True

    def test_mock_fallback_when_model_absent(self) -> None:
        """When GGUF model file is absent, a mock extraction must be returned."""
        extractor._llm = None
        with patch("os.path.exists", return_value=False):
            result = extractor.extract_structure(SAMPLE_TRANSCRIPT)

        assert isinstance(result, dict)
        assert "summary" in result
        # extraction_failed may be False in the mock path (it's a normal response)
        assert "speakers" in result

    def test_never_raises(self) -> None:
        """extract_structure() must never propagate an exception."""
        extractor._llm = None
        try:
            with patch("os.path.exists", return_value=False):
                result = extractor.extract_structure("")
            assert isinstance(result, dict)
        except Exception as exc:  # noqa: BLE001
            pytest.fail(f"extract_structure() raised unexpectedly: {exc}")
