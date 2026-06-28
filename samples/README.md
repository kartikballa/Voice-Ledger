# VoiceLedger — Sample Audio Files

> This folder holds test audio files. **It is git-ignored** — never commit audio files.

## How to Create a Test Recording

Record a 2–3 minute voice memo on your phone or computer that simulates a real meeting.

### Example Script

> _"Okay, so in today's meeting we decided to use SQLite for storage.
> Kartik will complete the frontend by tomorrow evening.
> We also agreed to submit the Phase 2 demo before lunch.
> Alice will write the pytest test suite covering all three core modules.
> Any questions? No? Great, meeting adjourned."_

### Accepted Formats

| Format | Extension | Notes |
|--------|-----------|-------|
| WAV | `.wav` | Best quality, no conversion needed |
| MP3 | `.mp3` | Most common, works with pydub |
| M4A | `.m4a` | iPhone voice memo default |

Export your recording as any of the above and drop it in this folder.
The app accepts all three formats.

### Running the App Against Your File

```bash
uv run streamlit run app.py
```

1. Choose **New Meeting** from the sidebar.
2. Click **Upload File** and select your audio file.
3. Click **Process Meeting** and wait 30–90 seconds for local inference.
4. Click **Save to Database** to persist the structured record.
5. Navigate to **Past Meetings** to browse and search your saved records.
