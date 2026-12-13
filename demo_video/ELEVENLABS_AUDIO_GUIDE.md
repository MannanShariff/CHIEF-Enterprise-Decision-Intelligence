# ElevenLabs Narration Guide — CHIEF Product Demo

All 13 narration segments have been extracted verbatim from the original video script (`demo_video/video_content.py` / `demo_video/CHIEF_Narration.txt`) into plain-text files inside `demo_video/elevenlabs_narration/`.

- **Every segment is between 654 and 1,121 characters**, so none of the 13 chapters exceed ElevenLabs' per-generation character limit and no chapter had to be split.
- **Zero Markdown, timestamps, or stage directions** are included — copy and paste the exact contents of each `.txt` file directly into ElevenLabs.

---

## Where to Save Your Downloaded MP3 Files

Create (or save directly into) this directory:

```text
demo_video/elevenlabs_audio/
```

Save each downloaded file using the **exact expected filename** listed in the table below (`01_intro.mp3` through `13_close.mp3`).

> [!IMPORTANT]
> Use the **same ElevenLabs voice, model, and settings** across all 13 segments so tone, pacing, and timbre remain consistent throughout the 14-minute video.

---

## Recommended ElevenLabs Voice Settings

- **Voice Style**: Clear, authoritative, calm enterprise product narrator (e.g., *Brian*, *Daniel*, *Adam*, or *Rachel* — neutral English, non-theatrical).
- **Model**: **Eleven Multilingual v2** (best pacing and pronunciation of Indian names & currency like *Pune*, *Leena Das*, *Arjun Mehta*, *lakh*) or **Eleven Turbo v2.5** if you want slightly faster turnaround.
- **Voice Settings**:
  - **Stability**: `55%` – `65%` (0.55 – 0.65) — keeps delivery steady across 13 separate generations without sounding monotone.
  - **Similarity Boost**: `75%` – `80%` (0.75 – 0.80).
  - **Style Exaggeration**: `0%` – `15%` (0.00 – 0.15) — keep low for B2B enterprise clarity.
  - **Speaker Boost**: **ON**
  - **Speed**: `1.00x` (default). Do not rush it; `replace_narration.py` automatically adjusts scene holds to match your natural voice pacing.
- **Export Format**: MP3 (44.1 kHz, 128–192 kbps; standard ElevenLabs MP3 download works directly).

---

## Segment Order, Text Files, and Expected MP3 Filenames

| Order | Chapter Title | Text File to Copy (`demo_video/elevenlabs_narration/`) | Characters | Original Video Segment | Original Speech Duration | Save Audio As (`demo_video/elevenlabs_audio/`) |
| :---: | --- | --- | :---: | :---: | :---: | --- |
| 1 | CHIEF \| Clarity in every decision | `01_intro.txt` | 654 | 45.98s | 44.78s | `01_intro.mp3` |
| 2 | The five o'clock business problem | `02_story.txt` | 911 | 60.03s | 58.83s | `02_story.mp3` |
| 3 | How the decision is verified | `03_architecture.txt` | 870 | 62.50s | 61.30s | `03_architecture.mp3` |
| 4 | A manager's first decision | `04_overview.txt` | 1,081 | 73.00s | 71.79s | `04_overview.mp3` |
| 5 | Evidence you can inspect | `05_evidence.txt` | 944 | 62.80s | 61.60s | `05_evidence.mp3` |
| 6 | Six real review times | `06_history.txt` | 1,010 | 70.71s | 69.51s | `06_history.mp3` |
| 7 | Verified answers, optional AI prose | `07_assistant.txt` | 1,054 | 72.83s | 71.63s | `07_assistant.mp3` |
| 8 | Eight safe what-if scenarios | `08_scenarios.txt` | 987 | 70.00s | 68.79s | `08_scenarios.mp3` |
| 9 | The independent ten-thousand-person environment | `09_rollout.txt` | 1,034 | 68.47s | 67.27s | `09_rollout.mp3` |
| 10 | Security boundaries | `10_security.txt` | 1,009 | 69.97s | 68.75s | `10_security.mp3` |
| 11 | Correctness and measured performance | `11_performance.txt` | 1,121 | 74.64s | 73.44s | `11_performance.mp3` |
| 12 | Preferences and integration status | `12_settings.txt` | 843 | 58.18s | 56.98s | `12_settings.mp3` |
| 13 | Verified decisions. Explainable evidence. | `13_close.txt` | 702 | 51.43s | 50.23s | `13_close.mp3` |

**Total Original Video Duration**: `840.55s` (~14 minutes 01 second)

---

## Next Step Once You Download All 13 MP3s

1. Place all 13 MP3 files in `demo_video/elevenlabs_audio/`.
2. Let me know in chat — I will run `demo_video/replace_narration.py` to:
   - Measure every MP3 duration with `ffprobe`
   - Normalize audio loudness (EBU R128, zero clipping)
   - Synchronize every screen recording's static pauses and holds so every click, dialog, and result matches the new voice timing without altering voice speed
   - Render `demo_video/CHIEF_Final_Product_Demo.mp4` (1920x1080 H.264 + AAC) and `demo_video/CHIEF_Final_Subtitles.srt`
   - Validate playback, streams, and audio-video synchronization.
