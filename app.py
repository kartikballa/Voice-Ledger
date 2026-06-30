# VoiceLedger — app.py
# Copyright (C) 2026 Kartik Balla
# GNU General Public License v3 — see LICENSE for details.
"""
app.py — Streamlit entry point for VoiceLedger.

Two pages:
  • New Meeting  — audio upload / mic recording → pipeline → save
  • Past Meetings — search, browse, and expand stored meeting records

Run with:  uv run streamlit run app.py
"""

import os
import tempfile
import uuid
from datetime import datetime

import streamlit as st

from database import get_all_meetings, init_db, save_meeting, search_meetings
from schema import validate_meeting

# ── AI module imports (conditional — not available on Streamlit Cloud) ─────────
try:
    from extractor import extract_structure
    from transcriber import get_audio_duration, transcribe_audio

    LOCAL_AI_AVAILABLE = True
except ImportError:
    LOCAL_AI_AVAILABLE = False

# ── Cloud / local detection ───────────────────────────────────────────────────
IS_CLOUD = os.environ.get("STREAMLIT_SHARING_MODE") is not None or not LOCAL_AI_AVAILABLE

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="VoiceLedger",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp { background: #0b0d12; color: #e2e8f0; }

.vl-header {
    font-size: 2.4rem;
    font-weight: 700;
    background: linear-gradient(135deg, #38bdf8 0%, #818cf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.25rem;
}
.vl-sub {
    color: #64748b;
    font-size: 1rem;
    margin-bottom: 2rem;
}
.vl-card {
    background: rgba(30, 41, 59, 0.45);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.2rem;
    backdrop-filter: blur(10px);
}
.vl-badge {
    display: inline-block;
    background: rgba(56,189,248,0.12);
    color: #38bdf8;
    border: 1px solid rgba(56,189,248,0.25);
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 0.8rem;
    font-weight: 500;
    margin: 2px 3px;
}
.vl-owner { color: #fb7185; font-weight: 600; }
.vl-cloud-banner {
    background: linear-gradient(90deg,#1e293b,#0f172a);
    border: 1px solid rgba(251,113,133,0.3);
    border-radius: 10px;
    padding: 1rem 1.4rem;
    color: #fda4af;
    font-size: 0.95rem;
    margin-bottom: 1.5rem;
}
</style>
""",
    unsafe_allow_html=True,
)

# ── Init DB ───────────────────────────────────────────────────────────────────
init_db()

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.markdown(
    "<h2 style='text-align:center;color:#38bdf8;margin-bottom:0'>🎙️ VoiceLedger</h2>",
    unsafe_allow_html=True,
)
st.sidebar.markdown(
    "<p style='text-align:center;font-size:0.85rem;color:#64748b;margin-top:4px'>"
    "Offline-first Meeting Intelligence</p>",
    unsafe_allow_html=True,
)
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigate",
    ["🆕 New Meeting", "📋 Past Meetings"],
    label_visibility="collapsed",
)

st.sidebar.divider()
st.sidebar.caption("💡 Wi-Fi can be OFF during local inference.")
if IS_CLOUD:
    st.sidebar.caption("☁️ Cloud Preview (AI unavailable)")
elif LOCAL_AI_AVAILABLE:
    st.sidebar.caption("🖥️ Local (Full AI)")
else:
    st.sidebar.caption("🖥️ Local (AI deps missing — run uv sync)")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: NEW MEETING
# ═══════════════════════════════════════════════════════════════════════════════
if page == "🆕 New Meeting":
    st.markdown("<h1 class='vl-header'>New Meeting</h1>", unsafe_allow_html=True)
    st.markdown(
        "<p class='vl-sub'>Upload or record audio → transcribe → extract structure → save locally.</p>",
        unsafe_allow_html=True,
    )

    # ── Cloud mode banner ─────────────────────────────────────────────────────
    if IS_CLOUD:
        st.markdown(
            """<div class="vl-cloud-banner">
            ⚠️ <strong>Hosted Preview Mode</strong><br>
            VoiceLedger runs fully offline on your local machine.
            This hosted version is for demo preview only.
            To run with full AI capabilities, clone the repo and follow the README setup.
            </div>""",
            unsafe_allow_html=True,
        )

    col_input, col_output = st.columns([1, 1], gap="large")

    with col_input:
        st.markdown("<div class='vl-card'>", unsafe_allow_html=True)
        st.subheader("1 · Audio Source")

        input_mode = st.radio(
            "Input mode",
            ["Upload File", "Record from Mic"],
            horizontal=True,
        )

        audio_bytes: bytes | None = None
        filename = ""

        if input_mode == "Upload File":
            uploaded = st.file_uploader(
                "Drop an audio file here",
                type=["mp3", "wav", "m4a"],
                help="Supports MP3, WAV, M4A",
            )
            if uploaded is not None:
                audio_bytes = uploaded.read()
                filename = uploaded.name
                st.audio(audio_bytes)
        else:
            try:
                from audio_recorder_streamlit import audio_recorder  # type: ignore[import]

                wav_data = audio_recorder()
                if wav_data is not None:
                    audio_bytes = wav_data
                    filename = "mic_recording.wav"
                    st.audio(audio_bytes, format="audio/wav")
            except Exception:
                st.warning("st-audiorec not available — please upload a file instead.")

        st.markdown("</div>", unsafe_allow_html=True)

        if audio_bytes is not None:
            st.markdown(f"**File:** `{filename}` · {len(audio_bytes) / 1024:.1f} KB")

            if IS_CLOUD:
                st.info("Full pipeline disabled in cloud preview. Run locally for inference.")
            else:
                if st.button("🚀 Process Meeting", use_container_width=True, type="primary"):
                    with tempfile.NamedTemporaryFile(
                        suffix=os.path.splitext(filename)[-1] or ".wav",
                        delete=False,
                    ) as tmp:
                        tmp.write(audio_bytes)
                        tmp_path = tmp.name

                    try:
                        # ── Step 1: Transcription ──────────────────────────
                        with st.spinner("Transcribing audio locally... (30–60 s)"):
                            duration = get_audio_duration(tmp_path)
                            t_result = transcribe_audio(tmp_path)

                        if t_result.get("error"):
                            st.error(f"Transcription error: {t_result['error']}")
                        else:
                            st.session_state["transcript"] = t_result["text"]
                            st.session_state["duration"] = duration
                            st.success("✅ Transcription complete.")

                            # ── Step 2: Extraction ─────────────────────────
                            with st.spinner("Extracting structure with local AI..."):
                                extracted = extract_structure(t_result["text"])
                            st.session_state["extracted"] = extracted
                            st.success("✅ Structure extracted.")

                    finally:
                        if os.path.exists(tmp_path):
                            os.unlink(tmp_path)

    # ── Output column ─────────────────────────────────────────────────────────
    with col_output:
        st.markdown("<div class='vl-card'>", unsafe_allow_html=True)
        st.subheader("2 · Structured Output")

        transcript = st.session_state.get("transcript")
        extracted = st.session_state.get("extracted") or {}

        if transcript:
            with st.expander("📄 View Transcript"):
                st.text_area(
                    "Transcript",
                    transcript,
                    height=180,
                    disabled=True,
                    label_visibility="collapsed",
                )

        if extracted:
            st.json(extracted)

            if not extracted.get("extraction_failed"):
                if st.button("💾 Save to Database", use_container_width=True):
                    meeting: dict = {
                        "meeting_id": str(uuid.uuid4()),
                        "timestamp": datetime.now().isoformat(),
                        "duration_seconds": int(st.session_state.get("duration", 0)),
                        "audio_filename": filename,
                        "transcript": transcript or "",
                        **{
                            k: extracted.get(k, v)
                            for k, v in {
                                "summary": "",
                                "speakers": [],
                                "action_items": [],
                                "decisions": [],
                                "tags": [],
                            }.items()
                        },
                    }
                    if validate_meeting(meeting):
                        ok = save_meeting(meeting)
                        if ok:
                            st.success("✅ Meeting saved to local database.")
                            st.session_state.pop("transcript", None)
                            st.session_state.pop("extracted", None)
                        else:
                            st.error("Failed to save. Check logs.")
                    else:
                        st.error("Schema validation failed — check required fields.")
        else:
            st.info("Process an audio file to see results here.")

        st.markdown("</div>", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: PAST MEETINGS
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "📋 Past Meetings":
    st.markdown("<h1 class='vl-header'>Past Meetings</h1>", unsafe_allow_html=True)
    st.markdown(
        "<p class='vl-sub'>Browse, search, and review all locally stored meeting records.</p>",
        unsafe_allow_html=True,
    )

    query = st.text_input("🔍 Search meetings", placeholder="e.g. SQLite, sprint, budget…")

    meetings = search_meetings(query) if query else get_all_meetings()

    if not meetings:
        st.info("No meetings found. Process some audio to get started!")
    else:
        st.caption(f"{len(meetings)} meeting(s) found.")
        for mtg in meetings:
            with st.container():
                st.markdown(
                    f"""<div class='vl-card'>
                    <strong>🎙️ {mtg.get('audio_filename','(unknown)')}</strong>
                    <span style='float:right;font-size:0.8rem;color:#64748b'>
                    {mtg.get('timestamp','')[:19].replace('T',' ')}</span><br>
                    <span style='color:#94a3b8;font-size:0.85rem'>
                    ID: {mtg.get('meeting_id','')}</span><br><br>
                    <strong>Summary:</strong> {mtg.get('summary','—')}
                    </div>""",
                    unsafe_allow_html=True,
                )

                with st.expander(f"Expand — {mtg.get('audio_filename','meeting')}"):
                    c1, c2 = st.columns(2)
                    with c1:
                        st.markdown("**Speakers**")
                        for spk in mtg.get("speakers", []):
                            st.markdown(
                                f"<span class='vl-badge'>{spk}</span>",
                                unsafe_allow_html=True,
                            )
                    with c2:
                        st.markdown("**Tags**")
                        for tag in mtg.get("tags", []):
                            st.markdown(
                                f"<span class='vl-badge'>{tag}</span>",
                                unsafe_allow_html=True,
                            )

                    st.markdown("**Action Items**")
                    for item in mtg.get("action_items", []):
                        st.markdown(
                            f"- <span class='vl-owner'>[{item['owner']}]</span> "
                            f"{item['task']} *(Due: {item.get('due') or 'N/A'})*",
                            unsafe_allow_html=True,
                        )

                    st.markdown("**Decisions**")
                    for dec in mtg.get("decisions", []):
                        st.markdown(f"- ✅ {dec}")

                    st.text_area(
                        "Full Transcript",
                        mtg.get("transcript", ""),
                        height=150,
                        disabled=True,
                    )

                    # JSON export
                    import json

                    st.download_button(
                        "⬇️ Export JSON",
                        data=json.dumps(mtg, indent=2),
                        file_name=f"meeting_{mtg.get('meeting_id','unknown')[:8]}.json",
                        mime="application/json",
                    )
