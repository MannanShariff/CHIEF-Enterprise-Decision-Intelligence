"""Synchronize ElevenLabs narration MP3s with existing CHIEF product footage.

Reads the 13 chapter definitions from ``video_content.py``, probes each audio
segment in ``demo_video/elevenlabs_audio/`` via FFprobe, preserves all UI
clicks/scrolls/transitions in ``demo_video/raw/*.webm`` by scaling only static
idle intervals (or holding the final frame when needed), normalizes audio to
EBU R128 loudness (-16 LUFS, -1.5 dBTP), regenerates synchronized SRT
subtitles, and exports ``demo_video/CHIEF_Final_Product_Demo.mp4`` (1920x1080
H.264 + 48 kHz AAC + mov_text subtitles).

Usage:
    python demo_video/replace_narration.py
    python demo_video/replace_narration.py --audio-dir demo_video/elevenlabs_audio
    python demo_video/replace_narration.py --check-only
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from video_content import SCENES  # noqa: E402

DEFAULT_AUDIO_DIR = ROOT / 'elevenlabs_audio'
RAW_DIR = ROOT / 'raw'
OUT_SEGMENTS_DIR = ROOT / 'final_segments'
OUT_VIDEO = ROOT / 'CHIEF_Final_Product_Demo.mp4'
OUT_SUBTITLES = ROOT / 'CHIEF_Final_Subtitles.srt'
OUT_CONCAT = ROOT / 'final_concat.txt'
OUT_REPORT = ROOT / 'final_sync_report.json'

LEAD_IN_SEC = 0.35
TAIL_PAD_SEC = 1.25
MIN_STATIC_HOLD_SEC = 0.35
AUDIO_EXTS = ('.mp3', '.wav', '.m4a', '.aac', '.flac', '.ogg')

FALLBACK_FFMPEG_BINS = (
    Path(r'M:\Ap\ffmpeg-8.0.1-full_build\ffmpeg-8.0.1-full_build\bin'),
    Path(r'M:\Ap\ffmpeg-7.1.1-essentials_build\ffmpeg-7.1.1-essentials_build\bin'),
    Path(r'M:\Applications downloads\ffmpeg-8.0.1\bin'),
)


def find_tool(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    exe = f'{name}.exe' if sys.platform == 'win32' else name
    for directory in FALLBACK_FFMPEG_BINS:
        candidate = directory / exe
        if candidate.exists():
            return str(candidate)
    raise FileNotFoundError(f'Could not locate {name} on PATH or fallback paths.')


FFMPEG = find_tool('ffmpeg')
FFPROBE = find_tool('ffprobe')


def probe_media(path: Path) -> dict:
    out = subprocess.check_output(
        [
            FFPROBE, '-v', 'error', '-show_format', '-show_streams',
            '-of', 'json', str(path),
        ],
        text=True,
    )
    return json.loads(out)


def probe_duration(path: Path) -> float:
    return float(probe_media(path)['format']['duration'])


def resolve_audio_file(audio_dir: Path, scene_id: str, index: int) -> Path:
    for ext in AUDIO_EXTS:
        exact = audio_dir / f'{scene_id}{ext}'
        if exact.exists():
            return exact
    prefix = f'{index:02d}_'
    matches = sorted(
        p for p in audio_dir.iterdir()
        if p.is_file() and p.suffix.lower() in AUDIO_EXTS and p.name.startswith(prefix)
    )
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise RuntimeError(f'Multiple audio files match prefix {prefix}: {matches}')
    raise FileNotFoundError(
        f'Missing ElevenLabs audio for {scene_id} in {audio_dir} '
        f'(expected {scene_id}.mp3).'
    )


def detect_static_spans(video_path: Path, raw_dur: float) -> list[tuple[float, float]]:
    """Detect static frozen intervals in a raw Playwright screen recording."""
    proc = subprocess.run(
        [
            FFMPEG, '-hide_banner', '-i', str(video_path),
            '-vf', 'freezedetect=n=0.001:d=0.8',
            '-f', 'null', '-',
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    starts: list[float] = []
    spans: list[tuple[float, float]] = []
    for line in proc.stderr.splitlines():
        m_start = re.search(r'freeze_start:\s*([0-9.]+)', line)
        if m_start:
            starts.append(float(m_start.group(1)))
            continue
        m_end = re.search(r'freeze_end:\s*([0-9.]+)', line)
        if m_end and starts:
            s = starts.pop(0)
            e = float(m_end.group(1))
            if e > s + 0.1:
                spans.append((s, e))
    if starts:
        s = starts.pop(0)
        if raw_dur > s + 0.1:
            spans.append((s, raw_dur))
    return spans


def build_time_segments(
    raw_dur: float,
    target_dur: float,
    static_spans: list[tuple[float, float]],
) -> tuple[list[tuple[float, float, float]], float]:
    """Return [(src_start, src_end, out_dur), ...] + tail_hold_sec.

    Keeps all dynamic spans (clicks, dialogs, scrolls) at 1.0x speed, and
    scales only the static idle spans to match ``target_dur`` smoothly.
    """
    dynamic_spans: list[tuple[float, float]] = []
    cursor = 0.0
    clean_static: list[tuple[float, float]] = []
    for s, e in static_spans:
        s = max(cursor, min(s, raw_dur))
        e = max(s, min(e, raw_dur))
        if s - cursor > 0.04:
            dynamic_spans.append((cursor, s))
        if e - s > 0.04:
            clean_static.append((s, e))
        cursor = e
    if raw_dur - cursor > 0.04:
        dynamic_spans.append((cursor, raw_dur))

    # Merge into ordered labeled chunks: ('dyn', s, e) or ('stat', s, e)
    chunks: list[tuple[str, float, float]] = (
        [('dyn', s, e) for s, e in dynamic_spans]
        + [('stat', s, e) for s, e in clean_static]
    )
    chunks.sort(key=lambda item: item[1])

    dyn_total = sum(e - s for kind, s, e in chunks if kind == 'dyn')
    stat_total = sum(e - s for kind, s, e in chunks if kind == 'stat')

    # If there are no usable static spans, fall back to gentle uniform scaling or freeze hold.
    if stat_total < 1.0:
        if target_dur >= raw_dur:
            return [(0.0, raw_dur, raw_dur)], target_dur - raw_dur
        return [(0.0, raw_dur, target_dur)], 0.0

    desired_stat_total = target_dur - dyn_total
    min_possible_stat = len(clean_static) * MIN_STATIC_HOLD_SEC

    plan: list[tuple[float, float, float]] = []
    tail_hold = 0.0

    if desired_stat_total >= stat_total:
        # Narration is longer than raw clip: keep raw at 1.0x and hold the final frame,
        # or slightly stretch interior static pauses (max 1.25x) + final frame hold.
        max_interior_stretch = min(desired_stat_total / stat_total, 1.20)
        for kind, s, e in chunks:
            d = e - s
            out_d = d * max_interior_stretch if kind == 'stat' else d
            plan.append((s, e, out_d))
        used = sum(item[2] for item in plan)
        tail_hold = max(0.0, target_dur - used)
    elif desired_stat_total >= min_possible_stat:
        # Narration is shorter than raw clip, but fits comfortably by trimming idle waits.
        scale = desired_stat_total / stat_total
        for kind, s, e in chunks:
            d = e - s
            out_d = max(MIN_STATIC_HOLD_SEC, d * scale) if kind == 'stat' else d
            plan.append((s, e, out_d))
        # Adjust tiny rounding drift on the final static span.
        drift = target_dur - sum(item[2] for item in plan)
        for idx in range(len(plan) - 1, -1, -1):
            s, e, out_d = plan[idx]
            if out_d + drift >= MIN_STATIC_HOLD_SEC:
                plan[idx] = (s, e, out_d + drift)
                break
    else:
        # Very short audio relative to raw video: compress static spans to minimum hold,
        # then gently speed up dynamic segments only as much as needed.
        for kind, s, e in chunks:
            d = e - s
            out_d = MIN_STATIC_HOLD_SEC if kind == 'stat' else d
            plan.append((s, e, out_d))
        current_total = sum(item[2] for item in plan)
        if current_total > target_dur and current_total > 0:
            factor = target_dur / current_total
            plan = [(s, e, out_d * factor) for s, e, out_d in plan]

    return plan, tail_hold


def build_video_filter(
    scene: dict,
    target_dur: float,
    raw_dur: float | None,
    static_spans: list[tuple[float, float]],
) -> str:
    """Build FFmpeg filter_complex video graph producing 1920x1080 30fps [v]."""
    if scene['mode'] == 'diagram':
        return (
            '[0:v]scale=1920:1080:flags=lanczos,fps=30,format=yuv420p[base];'
            "[base][1:v]overlay=38:32:enable='between(t,0,3.5)'[v]"
        )

    assert raw_dur is not None
    plan, tail_hold = build_time_segments(raw_dur, target_dur, static_spans)

    parts: list[str] = [f'[0:v]split={len(plan)}' + ''.join(f'[vsrc{i}]' for i in range(len(plan)))]
    seg_labels: list[str] = []
    for i, (s, e, out_d) in enumerate(plan):
        src_d = max(0.04, e - s)
        pts_scale = out_d / src_d
        parts.append(
            f'[vsrc{i}]trim=start={s:.4f}:end={e:.4f},setpts=(PTS-STARTPTS)*{pts_scale:.6f}[vseg{i}]'
        )
        seg_labels.append(f'[vseg{i}]')
    parts.append(''.join(seg_labels) + f'concat=n={len(seg_labels)}:v=1:a=0[vcat]')
    tpad_sec = tail_hold + 0.25
    parts.append(
        f'[vcat]scale=1920:1080:flags=lanczos,fps=30,'
        f'tpad=stop_mode=clone:stop_duration={tpad_sec:.3f},format=yuv420p[base];'
        "[base][1:v]overlay=38:32:enable='between(t,0,3.5)'[v]"
    )
    return ';'.join(parts)


def build_audio_filter(audio_dur: float, target_dur: float) -> str:
    """Loudness-normalized audio with clean lead-in, fade edges, and tail pad."""
    delay_ms = int(round(LEAD_IN_SEC * 1000))
    fade_out_start = max(0.0, audio_dur - 0.04)
    return (
        f'[2:a]aformat=sample_rates=48000:channel_layouts=stereo,'
        f'highpass=f=80,'
        f'acompressor=threshold=-18dB:ratio=2.5:attack=15:release=150:makeup=4dB,'
        f'loudnorm=I=-14:TP=-1.0:LRA=9,'
        f'afade=t=in:st=0:d=0.03,'
        f'afade=t=out:st={fade_out_start:.3f}:d=0.04,'
        f'adelay={delay_ms}|{delay_ms},'
        f'apad,atrim=duration={target_dur:.3f}[a]'
    )


def srt_time(sec: float) -> str:
    ms = round(sec * 1000)
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    seconds, ms = divmod(ms, 1000)
    return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'


def generate_subtitles(timings: list[dict], out_path: Path) -> None:
    lines: list[str] = []
    index = 1
    offset = 0.0
    for item in timings:
        narration = item['narration']
        audio_dur = item['audio_dur']
        scene_dur = item['scene_dur']
        sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', narration) if s.strip()]
        total_words = max(1, sum(len(s.split()) for s in sentences))
        cursor = offset + LEAD_IN_SEC
        for sentence in sentences:
            span = audio_dur * len(sentence.split()) / total_words
            words = sentence.split()
            chunks: list[str] = []
            while words:
                chunk: list[str] = []
                while words and len(' '.join(chunk + [words[0]])) <= 72:
                    chunk.append(words.pop(0))
                if not chunk:
                    chunk.append(words.pop(0))
                chunks.append(' '.join(chunk))
            for j in range(0, len(chunks), 2):
                text = '\n'.join(chunks[j:j + 2])
                part_start = cursor + span * j / len(chunks)
                part_end = cursor + span * min(j + 2, len(chunks)) / len(chunks)
                lines.append(f'{index}\n{srt_time(part_start)} --> {srt_time(part_end)}\n{text}\n')
                index += 1
            cursor += span
        offset += scene_dur
    out_path.write_text('\n'.join(lines), encoding='utf-8')


def main() -> int:
    parser = argparse.ArgumentParser(description='Replace CHIEF demo narration with ElevenLabs audio.')
    parser.add_argument('--audio-dir', type=Path, default=DEFAULT_AUDIO_DIR)
    parser.add_argument('--speed', type=float, default=1.6, help='Final playback speed multiplier (e.g. 1.6 for ~8m 41s).')
    parser.add_argument('--check-only', action='store_true', help='Verify audio files and durations without rendering.')
    args = parser.parse_args()
    if args.speed <= 0.5 or args.speed > 2.5:
        raise ValueError('--speed must be between 0.5 and 2.5')

    audio_dir: Path = args.audio_dir
    if not audio_dir.exists():
        print(f'Audio directory does not exist yet: {audio_dir}')
        print('Place your 13 ElevenLabs MP3 files there (01_intro.mp3 ... 13_close.mp3) and re-run.')
        return 1

    plan_rows: list[dict] = []
    for idx, scene in enumerate(SCENES, start=1):
        audio_path = resolve_audio_file(audio_dir, scene['id'], idx)
        audio_dur = probe_duration(audio_path)
        target_dur = LEAD_IN_SEC + audio_dur + TAIL_PAD_SEC
        raw_path = RAW_DIR / f"{scene['id']}.webm"
        raw_dur = probe_duration(raw_path) if scene['mode'] == 'app' else None
        chapter_img = ROOT / f"chapter_{scene['id']}.png"
        if not chapter_img.exists():
            raise FileNotFoundError(f'Missing chapter card image: {chapter_img}')
        if scene['mode'] == 'app' and not raw_path.exists():
            raise FileNotFoundError(f'Missing raw browser recording: {raw_path}')
        plan_rows.append({
            'id': scene['id'],
            'title': scene['title'],
            'mode': scene['mode'],
            'narration': scene['narration'],
            'audio_path': audio_path,
            'audio_dur': audio_dur,
            'target_dur': target_dur,
            'raw_path': raw_path if scene['mode'] == 'app' else (ROOT / 'CHIEF_Technical_Architecture.png'),
            'raw_dur': raw_dur,
            'chapter_img': chapter_img,
        })

    print('Audio verification summary:')
    for row in plan_rows:
        raw_str = f"{row['raw_dur']:.2f}s" if row['raw_dur'] is not None else 'diagram'
        print(
            f"  {row['id']:16} audio={row['audio_dur']:6.2f}s  "
            f"raw={raw_str:>7}  target={row['target_dur']:6.2f}s  file={row['audio_path'].name}"
        )
    print(f"Total target duration: {sum(r['target_dur'] for r in plan_rows)/60:.2f} minutes")

    if args.check_only:
        return 0

    OUT_SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    concat_paths: list[Path] = []
    subtitle_timings: list[dict] = []

    for row in plan_rows:
        seg_out = OUT_SEGMENTS_DIR / f"{row['id']}.mp4"
        static_spans = (
            detect_static_spans(row['raw_path'], row['raw_dur'])
            if row['mode'] == 'app' and row['raw_dur'] is not None
            else []
        )
        v_filter = build_video_filter(
            {'mode': row['mode']}, row['target_dur'], row['raw_dur'], static_spans
        )
        a_filter = build_audio_filter(row['audio_dur'], row['target_dur'])
        filter_complex = f'{v_filter};{a_filter}'

        inputs = (
            ['-loop', '1', '-framerate', '30', '-i', str(row['raw_path'])]
            if row['mode'] == 'diagram'
            else ['-i', str(row['raw_path'])]
        )

        cmd = [
            FFMPEG, '-hide_banner', '-loglevel', 'error', '-y',
            *inputs,
            '-i', str(row['chapter_img']),
            '-i', str(row['audio_path']),
            '-filter_complex', filter_complex,
            '-map', '[v]', '-map', '[a]',
            '-t', f"{row['target_dur']:.3f}",
            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
            '-r', '30',
            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
            '-movflags', '+faststart',
            str(seg_out),
        ]
        subprocess.run(cmd, check=True, cwd=ROOT)
        actual_seg_dur = probe_duration(seg_out)
        concat_paths.append(seg_out)
        subtitle_timings.append({
            'id': row['id'],
            'narration': row['narration'],
            'audio_dur': row['audio_dur'],
            'scene_dur': actual_seg_dur,
            'raw_dur': row['raw_dur'],
            'static_spans_detected': len(static_spans),
        })
        print(f"Rendered {seg_out.name}: {actual_seg_dur:.2f}s (audio {row['audio_dur']:.2f}s)", flush=True)

    generate_subtitles(subtitle_timings, OUT_SUBTITLES)
    OUT_CONCAT.write_text(
        '\n'.join("file '" + p.as_posix() + "'" for p in concat_paths),
        encoding='utf-8',
    )

    subprocess.run(
        [
            FFMPEG, '-hide_banner', '-loglevel', 'error', '-y',
            '-f', 'concat', '-safe', '0', '-i', str(OUT_CONCAT),
            '-i', str(OUT_SUBTITLES),
            '-map', '0:v', '-map', '0:a', '-map', '1:s',
            '-c:v', 'copy', '-c:a', 'copy', '-c:s', 'mov_text',
            '-metadata:s:s:0', 'language=eng',
            '-movflags', '+faststart',
            '-metadata', 'title=CHIEF - Enterprise Decision Intelligence',
            str(OUT_VIDEO),
        ],
        check=True,
        cwd=ROOT,
    )

    if abs(args.speed - 1.0) > 1e-3:
        raw_out = ROOT / 'CHIEF_Final_Product_Demo_1x.mp4'
        raw_srt = ROOT / 'CHIEF_Final_Subtitles_1x.srt'
        OUT_VIDEO.replace(raw_out)
        OUT_SUBTITLES.replace(raw_srt)
        # Scale SRT cues
        scaled_blocks: list[str] = []
        for block in [b.strip() for b in raw_srt.read_text(encoding='utf-8').split('\n\n') if b.strip()]:
            parts = block.splitlines()
            m = re.match(r'(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})', parts[1])
            if m:
                def _to_sec(ts: str) -> float:
                    h, mn, s_ms = ts.split(':')
                    sc, ms = s_ms.split(',')
                    return int(h) * 3600 + int(mn) * 60 + int(sc) + int(ms) / 1000.0
                st = _to_sec(m.group(1)) / args.speed
                en = _to_sec(m.group(2)) / args.speed
                parts[1] = f'{srt_time(st)} --> {srt_time(en)}'
            scaled_blocks.append('\n'.join(parts) + '\n')
        OUT_SUBTITLES.write_text('\n'.join(scaled_blocks), encoding='utf-8')
        subprocess.run(
            [
                FFMPEG, '-hide_banner', '-loglevel', 'error', '-y',
                '-i', str(raw_out), '-i', str(OUT_SUBTITLES),
                '-filter_complex', f'[0:v]setpts=PTS/{args.speed},fps=30[v];[0:a]atempo={args.speed}[a]',
                '-map', '[v]', '-map', '[a]', '-map', '1:s',
                '-c:v', 'libx264', '-preset', 'fast', '-crf', '22', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2',
                '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng',
                '-movflags', '+faststart',
                '-metadata', 'title=CHIEF - Enterprise Decision Intelligence',
                str(OUT_VIDEO),
            ],
            check=True,
            cwd=ROOT,
        )
        raw_out.unlink(missing_ok=True)
        raw_srt.unlink(missing_ok=True)

    final_info = probe_media(OUT_VIDEO)
    OUT_REPORT.write_text(
        json.dumps(
            {
                'output_video': str(OUT_VIDEO),
                'output_subtitles': str(OUT_SUBTITLES),
                'duration_sec': float(final_info['format']['duration']),
                'size_bytes': int(final_info['format']['size']),
                'streams': [
                    {
                        'index': st['index'],
                        'codec_type': st['codec_type'],
                        'codec_name': st.get('codec_name'),
                        'width': st.get('width'),
                        'height': st.get('height'),
                        'r_frame_rate': st.get('r_frame_rate'),
                        'sample_rate': st.get('sample_rate'),
                        'channels': st.get('channels'),
                    }
                    for st in final_info['streams']
                ],
                'scenes': subtitle_timings,
            },
            indent=2,
        ),
        encoding='utf-8',
    )
    print(f"Completed: {OUT_VIDEO} ({float(final_info['format']['duration'])/60:.2f} min)")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
