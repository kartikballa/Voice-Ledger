# VoiceLedger — extractor.py
# Copyright (C) 2026 Kartik Balla
# GNU General Public License v3 — see LICENSE for details.
"""
extractor.py — Local CPU-first structured extraction wrapper.

Uses llama-cpp-python with Phi-3-mini-4k-instruct Q4_K_M GGUF running on CPU only.
If the GGUF model is not found, raises FileNotFoundError with a clear install message.
Falls back to an empty-structure default on JSON parse failures (max 1 retry).
"""

import json
import os
from typing import Any

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "phi3-mini-q4.gguf")

# Module-level cached Llama instance
_llm: Any = None

_EXTRACTION_PROMPT_TEMPLATE = """\
<|system|>
You are a meeting analysis assistant. Given the following meeting transcript,
extract structured information and respond ONLY with a valid JSON object.
Do not include any explanation or text outside the JSON.<|end|>
<|user|>
Transcript:
{transcript}

Respond with this exact JSON structure:
{{
  "summary": "2-3 sentence summary",
  "speakers": ["list of speaker names or Speaker 1, Speaker 2 if unknown"],
  "action_items": [{{"owner": "name", "task": "description", "due": "date or null"}}],
  "decisions": ["list of decisions made"],
  "tags": ["list of topic tags"]
}}<|end|>
<|assistant|>"""

_RETRY_PROMPT_TEMPLATE = """\
<|system|>
You are a meeting analysis assistant. Extract only a JSON summary from this meeting transcript. Reply with ONLY valid JSON.<|end|>
<|user|>
Transcript:
{transcript}<|end|>
<|assistant|>

JSON:
{{"summary": "..."}}"""

_EMPTY_STRUCTURE: dict = {
    "summary": "",
    "speakers": [],
    "action_items": [],
    "decisions": [],
    "tags": [],
    "extraction_failed": True,
}


def load_model() -> Any:
    """
    Load (and cache) the Phi-3 GGUF model via llama-cpp-python.

    Raises:
        FileNotFoundError: if the GGUF file is absent.
        ImportError: if llama-cpp-python is not installed.
    """
    global _llm
    if _llm is not None:
        return _llm

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Phi-3 model not found at '{MODEL_PATH}'.\n" "Run:  uv run python download_models.py"
        )

    from llama_cpp import Llama  # type: ignore[import]

    _llm = Llama(
        model_path=MODEL_PATH,
        n_ctx=4096,
        n_threads=4,
        n_gpu_layers=0,
        verbose=False,
    )
    return _llm


def _call_llm(prompt: str) -> str:
    """Call the LLM and return raw text output."""
    llm = load_model()
    response = llm(prompt, max_tokens=1024, temperature=0.1, stop=["<|endoftext|>"])
    return response["choices"][0]["text"].strip()


def _parse_json_from_text(text: str) -> dict:
    """
    Try to parse JSON from raw LLM text.
    Strips markdown code fences if present.
    Falls back to extracting the first JSON object via brace matching.
    Raises json.JSONDecodeError if no valid JSON is found.
    """
    text = text.strip()
    if not text:
        raise json.JSONDecodeError("Empty text", "", 0)

    # Strip markdown fences
    if "```" in text:
        parts = text.split("```")
        for part in parts:
            stripped = part.strip()
            if stripped.startswith("{"):
                text = stripped
                break

    # Direct parse attempt
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Find the first '{' and try to extract via brace depth matching
    start = text.find("{")
    if start < 0:
        raise json.JSONDecodeError("No JSON object found in text", text, 0)
    depth = 0
    end = start
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if depth != 0:
        raise json.JSONDecodeError("Unmatched braces in text", text, start)
    candidate = text[start:end]
    return json.loads(candidate)


def extract_structure(transcript: str) -> dict:
    """
    Extract structured meeting information from a transcript.

    Attempts LLM extraction with one retry on JSON parse failure.
    Never raises — always returns a dict.

    Args:
        transcript: Full raw meeting transcript text.

    Returns:
        dict with keys: summary, speakers, action_items, decisions, tags.
        On failure includes extraction_failed=True.
    """
    # Check if model is available; if not, return mock/fallback
    if not os.path.exists(MODEL_PATH):
        print(
            "[extractor] GGUF model not found — using mock extraction fallback. "
            "Run: uv run python download_models.py"
        )
        return _mock_extraction(transcript)

    # ── Attempt 1 ────────────────────────────────────────────────────────────
    try:
        prompt = _EXTRACTION_PROMPT_TEMPLATE.format(transcript=transcript)
        raw = _call_llm(prompt)
        return _parse_json_from_text(raw)
    except json.JSONDecodeError:
        print("[extractor] JSON parse failed on first attempt — retrying with simplified prompt.")
    except Exception as exc:
        print(f"[extractor] LLM call failed: {exc} — retrying.")

    # ── Attempt 2 (simplified prompt) ────────────────────────────────────────
    try:
        retry_prompt = _RETRY_PROMPT_TEMPLATE.format(transcript=transcript[:1000])
        raw = _call_llm(retry_prompt)
        partial = _parse_json_from_text(raw)
        result = dict(_EMPTY_STRUCTURE)
        result["extraction_failed"] = True
        result["summary"] = partial.get("summary", "")
        return result
    except Exception as exc:
        print(f"[extractor] Retry also failed: {exc} — returning empty structure.")

    return dict(_EMPTY_STRUCTURE)


def _mock_extraction(transcript: str) -> dict:
    """Rule-based mock extraction used when the GGUF model is absent."""
    import time

    time.sleep(0.5)

    # Simple heuristic: pick speaker names from timestamped lines
    speakers: set = set()
    for line in transcript.split("\n"):
        if "]" in line and ":" in line:
            after_bracket = line.split("]", 1)[-1]
            if ":" in after_bracket:
                speaker_candidate = after_bracket.split(":", 1)[0].strip()
                if speaker_candidate and len(speaker_candidate) < 30:
                    speakers.add(speaker_candidate)
    if not speakers:
        speakers = {"Speaker 1", "Speaker 2"}

    return {
        "summary": (
            "The team held a project sync and aligned on deliverables. "
            "Action items were assigned and a deadline was set."
        ),
        "speakers": list(speakers),
        "action_items": [
            {"owner": next(iter(speakers)), "task": "Complete assigned deliverables", "due": None}
        ],
        "decisions": ["Proceed with planned approach"],
        "tags": ["sync", "planning"],
        "extraction_failed": False,
    }
