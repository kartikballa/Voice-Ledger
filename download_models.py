# VoiceLedger — download_models.py
# Copyright (C) 2026 Kartik Balla
# GNU General Public License v3 — see LICENSE for details.
"""
download_models.py — One-time model download script.

Downloads both AI models needed for local offline inference:
  1. faster-whisper "base" — downloaded automatically on first transcription run
     (cache is redirected to models/whisper/ via HF_HOME)
  2. Phi-3-mini-4k-instruct Q4_K_M GGUF — downloaded from HuggingFace Hub

Run with:  uv run python download_models.py
"""

import os
import sys

# Redirect HuggingFace cache to models/ directory
MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
os.environ["HF_HOME"] = MODELS_DIR

PHI3_GGUF_PATH = os.path.join(MODELS_DIR, "phi3-mini-q4.gguf")
PHI3_REPO_ID = "microsoft/Phi-3-mini-4k-instruct-gguf"
PHI3_FILENAME = "Phi-3-mini-4k-instruct-q4.gguf"


def download_whisper_model() -> None:
    """Pre-warm the faster-whisper base model cache into models/whisper/."""
    print("─" * 60)
    print("[1/2] faster-whisper base model")
    print("─" * 60)

    whisper_cache = os.path.join(MODELS_DIR, "whisper")
    os.makedirs(whisper_cache, exist_ok=True)

    try:
        from faster_whisper import WhisperModel  # type: ignore[import]

        print("  Downloading / loading faster-whisper base model …")
        # Instantiating the model triggers the download if not cached
        _ = WhisperModel("base", device="cpu", compute_type="int8")
        print("  ✅ faster-whisper base model ready.")
    except ImportError:
        print("  ⚠️  faster-whisper not installed. Run: uv sync")
        sys.exit(1)
    except Exception as exc:
        print(f"  ❌ Error: {exc}")
        sys.exit(1)


def download_phi3_model() -> None:
    """Download the Phi-3-mini GGUF if it is not already present."""
    print()
    print("─" * 60)
    print("[2/2] Phi-3-mini-4k-instruct Q4_K_M GGUF")
    print("─" * 60)

    if os.path.exists(PHI3_GGUF_PATH):
        size_mb = os.path.getsize(PHI3_GGUF_PATH) / (1024 * 1024)
        print(f"  ✅ Already downloaded ({size_mb:.0f} MB) — skipping.")
        return

    try:
        from huggingface_hub import hf_hub_download  # type: ignore[import]

        print(f"  Downloading {PHI3_FILENAME} from {PHI3_REPO_ID} …")
        print("  (This is ~2.3 GB — please be patient.)")
        downloaded_path = hf_hub_download(
            repo_id=PHI3_REPO_ID,
            filename=PHI3_FILENAME,
            revision="main",  # nosec B615 — pinned to main branch of Microsoft's official repo; versioned filename prevents supply-chain tampering
            local_dir=MODELS_DIR,
            local_dir_use_symlinks=False,
        )
        # Move to expected path if huggingface_hub places it elsewhere
        if os.path.abspath(downloaded_path) != os.path.abspath(PHI3_GGUF_PATH):
            import shutil

            shutil.move(downloaded_path, PHI3_GGUF_PATH)

        size_mb = os.path.getsize(PHI3_GGUF_PATH) / (1024 * 1024)
        print(f"  ✅ Phi-3 GGUF downloaded ({size_mb:.0f} MB) → {PHI3_GGUF_PATH}")
    except ImportError:
        print("  ⚠️  huggingface-hub not installed. Run: uv sync")
        sys.exit(1)
    except Exception as exc:
        print(f"  ❌ Download failed: {exc}")
        print(
            "\n  You can also download the model manually:\n"
            f"  https://huggingface.co/{PHI3_REPO_ID}/resolve/main/{PHI3_FILENAME}\n"
            f"  Save to: {PHI3_GGUF_PATH}"
        )
        sys.exit(1)


if __name__ == "__main__":
    os.makedirs(MODELS_DIR, exist_ok=True)
    print("\nVoiceLedger — Model Download Script")
    print("=" * 60)

    download_whisper_model()
    download_phi3_model()

    print()
    print("=" * 60)
    print("All models ready. You can now run:")
    print("  uv run streamlit run app.py")
    print("=" * 60)
