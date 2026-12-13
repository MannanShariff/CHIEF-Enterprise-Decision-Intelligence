# Reproduce the CHIEF video

The single deliverable is `CHIEF_Product_Demo.mp4`, a comprehensive video of the actual React/FastAPI application. `CHIEF_Subtitles.srt` is also provided; the MP4 includes a selectable subtitle track. The source script keeps scene recordings in `raw/` and encoded scenes in `segments/` so an interrupted run can resume.

## Requirements

- Windows, Python with `playwright` and `Pillow`, Google Chrome, FFmpeg and FFprobe on `PATH`.
- The CHIEF app already built and running locally. In `Renewal`, run `.\setup.ps1` if needed, then `.\start.ps1`.
- `System.Speech` with Microsoft Zira Desktop for offline English narration.

## Generate

From the workspace root in VS Code PowerShell:

```powershell
cd M:\E_backup\WorkElate-PS2
$env:CHIEF_DEMO_URL = 'http://127.0.0.1:8000/'
python demo_video\generate_demo.py
```

Set `CHIEF_DEMO_URL` to the exact local URL printed by `start.ps1` if the port differs. The script drives real controls via Playwright, records the existing application, creates one implementation diagram, narrates each scene offline and uses FFmpeg to encode the MP4. Scene 7 clicks **Explain with Gemini** once, so it may use one live API call when the key is configured. If the provider fails, the actual local fallback is recorded. No key is printed or saved in the video folder.

The script reuses existing narration WAVs, raw clips and encoded segments. To regenerate one failed scene, remove only its corresponding files in `raw/` and `segments/`, then rerun. To regenerate everything, move the prior output folder aside first.

## Playback and validation

Open `CHIEF_Product_Demo.mp4` in VLC or the Windows media player. In VLC, select the English subtitle track if captions are not shown automatically. `CHIEF_Subtitles.srt` can also be loaded separately. `ffprobe` reports the final stream dimensions, frame rate and duration.

The video intentionally labels the architecture image as an implementation diagram. Every dashboard shot is a recording of the actual application. The protected datasets and checker files are not modified by video generation.
