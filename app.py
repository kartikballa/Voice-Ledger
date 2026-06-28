import os
import uuid
from datetime import datetime
import streamlit as st

# Import project modules
from database import init_db, save_meeting, search_meetings, get_meeting
from transcriber import LocalTranscriber
from extractor import LocalExtractor
from schema import validate_schema

# Set page configuration with premium dark theme guidelines
st.set_page_config(
    page_title="VoiceLedger - Record, Structure, Own",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling via CSS
st.markdown("""
<style>
    /* Dark glassmorphism card container styling */
    .stApp {
        background-color: #0d0f12;
        color: #e2e8f0;
    }
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #38bdf8 0%, #818cf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        color: #94a3b8;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .card {
        background: rgba(30, 41, 59, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        backdrop-filter: blur(12px);
    }
    .badge {
        background: #1e293b;
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.2);
        padding: 0.2rem 0.6rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
        margin-right: 0.5rem;
    }
    .action-owner {
        font-weight: bold;
        color: #fb7185;
    }
</style>
""", unsafe_allow_html=True)

# Initialize database on startup
init_db()

# Sidebar navigation
st.sidebar.markdown("<h2 style='text-align: center; color: #38bdf8;'>VoiceLedger</h2>", unsafe_allow_html=True)
st.sidebar.markdown("<p style='text-align: center; font-size: 0.9rem; color: #94a3b8;'>Offline-first Meeting Intelligence</p>", unsafe_allow_html=True)
st.sidebar.divider()

page = st.sidebar.radio("Navigation", ["Process Audio", "Search & Browse History"])

# Check if running in Streamlit Cloud (environment variable or mock flag)
is_cloud = os.environ.get("STREAMLIT_SHARE") is not None

if is_cloud:
    st.sidebar.warning("⚠️ Running on Streamlit Cloud. Local Whisper & LLM models are unavailable. Using graceful fallback mode.")

st.sidebar.info("💡 **Offline-First Mode Active**: Wi-Fi can be completely turned off when running locally.")

if page == "Process Audio":
    st.markdown("<h1 class='main-header'>VoiceLedger Processing Center</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>Ingest audio files or record voice memos to extract structured records entirely locally.</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("1. Audio Source")
        
        upload_mode = st.radio("Choose Input Mode", ["Upload Audio File", "Record from Microphone"])
        
        audio_file = None
        duration = 0
        filename = ""
        
        if upload_mode == "Upload Audio File":
            uploaded_file = st.file_uploader("Upload MP3, WAV or M4A", type=["mp3", "wav", "m4a"])
            if uploaded_file is not None:
                audio_file = uploaded_file
                filename = uploaded_file.name
                # Simple file size based mock duration for demo
                duration = max(30, int(uploaded_file.size / 50000)) 
        else:
            st.info("Record audio directly from your mic using the stream component.")
            # st-audiorec wrapper placeholder
            try:
                from st_audiorec import st_audiorec
                wav_audio_data = st_audiorec()
                if wav_audio_data is not None:
                    audio_file = wav_audio_data
                    filename = "mic_recording.wav"
                    duration = 60 # Default placeholder duration
            except Exception as e:
                st.warning("Audio recorder module not initialized, upload file instead.")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        if audio_file is not None:
            if st.button("🚀 Process & Extract structured ledger", use_container_width=True):
                with st.spinner("Step 2/5: Transcribing audio using local faster-whisper..."):
                    # Save temporary file for whisper if it is an actual uploaded file
                    temp_path = "temp_audio_file.wav"
                    if isinstance(audio_file, bytes):
                        with open(temp_path, "wb") as f:
                            f.write(audio_file)
                    else:
                        with open(temp_path, "wb") as f:
                            f.write(audio_file.getbuffer())
                            
                    transcriber = LocalTranscriber()
                    t_result = transcriber.transcribe(temp_path)
                    
                    # Clean up temp file
                    if os.path.exists(temp_path):
                        os.remove(temp_path)
                        
                with st.spinner("Step 4/5: Extracting meeting analytics using Phi-3 LLM..."):
                    extractor = LocalExtractor()
                    structured_data = extractor.extract_structured_data(
                        transcript=t_result["transcript"],
                        audio_filename=filename,
                        duration_seconds=t_result.get("duration_seconds", duration)
                    )
                    
                with st.spinner("Step 5/5: Persisting structured record to SQLite database..."):
                    # Add UUID and Timestamp if fallback didn't provide
                    if "meeting_id" not in structured_data:
                        structured_data["meeting_id"] = str(uuid.uuid4())
                    if "timestamp" not in structured_data:
                        structured_data["timestamp"] = datetime.now().isoformat()
                        
                    validate_success = validate_schema(structured_data)
                    save_success = save_meeting(structured_data)
                    
                    if save_success:
                        st.success("✅ Meeting structured data successfully extracted and saved locally!")
                        st.session_state["last_meeting_id"] = structured_data["meeting_id"]
                    else:
                        st.error("Failed to save meeting structure. Check data types.")
                        
    with col2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.subheader("2. Structured Output Preview")
        
        last_id = st.session_state.get("last_meeting_id")
        if last_id:
            record = get_meeting(last_id)
            if record:
                st.write(f"**Meeting ID**: `{record['meeting_id']}`")
                st.write(f"**Processed At**: {record['timestamp']}")
                st.write(f"**Duration**: {record['duration_seconds']} seconds")
                st.write(f"**Audio File**: {record['audio_filename']}")
                
                st.divider()
                st.markdown(f"### Summary\n{record['summary']}")
                
                col_speakers, col_tags = st.columns(2)
                with col_speakers:
                    st.markdown("### Speakers")
                    for spk in record.get("speakers", []):
                        st.markdown(f"<span class='badge'>{spk}</span>", unsafe_allow_html=True)
                with col_tags:
                    st.markdown("### Tags")
                    for t in record.get("tags", []):
                        st.markdown(f"<span class='badge'>{t}</span>", unsafe_allow_html=True)
                        
                st.divider()
                st.markdown("### Action Items")
                for item in record.get("action_items", []):
                    st.markdown(f"- <span class='action_owner'>[{item['owner']}]</span>: {item['task']} *(Due: {item['due'] or 'N/A'})*", unsafe_allow_html=True)
                    
                st.markdown("### Decisions")
                for dec in record.get("decisions", []):
                    st.markdown(f"- ✅ {dec}")
                    
                with st.expander("Show Full Raw Transcript"):
                    st.text(record["transcript"])
            else:
                st.info("No record preview available.")
        else:
            st.info("Process an audio file to view structured extraction.")
        st.markdown("</div>", unsafe_allow_html=True)

elif page == "Search & Browse History":
    st.markdown("<h1 class='main-header'>Meeting Ledger Archive</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>Query transcripts, browse summaries, and review past meeting insights locally.</p>", unsafe_allow_html=True)
    
    search_query = st.text_input("🔍 Search transcripts, summaries, or tags", placeholder="e.g. database schema")
    
    meetings = search_meetings(search_query)
    
    if not meetings:
        st.info("No meetings found matching that query.")
    else:
        for mtg in meetings:
            st.markdown(f"""
            <div class='card'>
                <h3>🎙️ {mtg['audio_filename']}</h3>
                <p style='font-size:0.85rem; color:#94a3b8;'>Meeting ID: {mtg['meeting_id']} | Date: {mtg['timestamp']}</p>
                <p><strong>Summary:</strong> {mtg['summary']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            with st.expander(f"View complete ledger details for {mtg['audio_filename']}"):
                full_mtg = get_meeting(mtg["meeting_id"])
                
                col_sp, col_tg = st.columns(2)
                with col_sp:
                    st.write("**Speakers:** " + ", ".join(full_mtg.get("speakers", [])))
                with col_tg:
                    st.write("**Tags:** " + ", ".join(full_mtg.get("tags", [])))
                    
                st.write("**Action Items:**")
                for item in full_mtg.get("action_items", []):
                    st.write(f"- **{item['owner']}**: {item['task']} (Due: {item['due']})")
                    
                st.write("**Decisions:**")
                for dec in full_mtg.get("decisions", []):
                    st.write(f"- ✅ {dec}")
                    
                st.text_area("Transcript", full_mtg["transcript"], height=150, disabled=True)
