"""Record the real CHIEF browser and produce one narrated Full HD MP4.

Run from demo_video with `python generate_demo.py`. The frontend is never edited.
The only non-browser scene is a clearly identified implementation diagram.
"""
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from video_content import SCENES

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent / 'Renewal'
RAW = ROOT / 'raw'
WAV = ROOT / 'narration_wav'
SEGMENTS = ROOT / 'segments'
URL = os.environ.get('CHIEF_DEMO_URL', 'http://127.0.0.1:8000/')
CHROME = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
FONT = Path(r'C:\Windows\Fonts\segoeui.ttf')
FONT_BOLD = Path(r'C:\Windows\Fonts\segoeuib.ttf')


def run(*args):
    subprocess.run(args, check=True, cwd=ROOT)


def probe(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
                                   'format=duration', '-of', 'json', str(path)])
    return float(json.loads(out)['format']['duration'])


def font(size, bold=False):
    return ImageFont.truetype(str(FONT_BOLD if bold else FONT), size)


def graphics():
    image = Image.new('RGB', (1920, 1080), '#f7f8fa')
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((94, 80, 1826, 1000), radius=28, fill='white', outline='#e2e7ed', width=2)
    d.rounded_rectangle((140, 122, 208, 190), radius=14, fill='#0f766e')
    d.text((157, 131), 'C', font=font(43, True), fill='white')
    d.text((226, 126), 'CHIEF', font=font(48, True), fill='#182230')
    d.text((142, 215), 'How the real implementation works', font=font(39, True), fill='#182230')
    d.text((142, 280), 'Each arrow is a real data or API boundary', font=font(25), fill='#526071')
    boxes = [
        ('Official JSONL records', 'Agreement · mail · tasks · policy'),
        ('Python indexes', 'Organization · room · ID · time'),
        ('Access and time checks', 'Fixed viewer · eligible evidence'),
        ('Deterministic engine', 'Exact price · approval · follow-up'),
        ('FastAPI', 'Authorized decision endpoints'),
        ('React workspace', 'Overview · evidence · history · scenarios'),
    ]
    x0, y0, w, h, gap = 142, 355, 790, 130, 36
    for i, (heading, sub) in enumerate(boxes):
        col, row = i % 2, i // 2
        x, y = x0 + col * (w + gap), y0 + row * (h + 50)
        d.rounded_rectangle((x, y, x+w, y+h), radius=14, fill='#f5f9f8', outline='#c7ddd8', width=2)
        d.ellipse((x+24, y+36, x+72, y+84), fill='#0f766e')
        d.text((x+39, y+42), str(i+1), font=font(25, True), fill='white')
        d.text((x+90, y+25), heading, font=font(29, True), fill='#182230')
        d.text((x+90, y+72), sub, font=font(19), fill='#526071')
    d.rounded_rectangle((142, 918, 1778, 966), radius=10, fill='#e8f4f1')
    d.text((165, 928), 'Optional Gemini prose: sanitized categories only  |  Official evaluation: fully offline',
           font=font(22, True), fill='#0f766e')
    image.save(ROOT / 'CHIEF_Technical_Architecture.png')


def chapter_card(title, path):
    image = Image.new('RGBA', (1200, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((0, 0, 1190, 142), radius=14, fill=(24, 34, 48, 235))
    d.rounded_rectangle((0, 0, 12, 142), radius=5, fill='#41b3a3')
    d.text((35, 18), 'CHIEF  /  ENTERPRISE DECISION INTELLIGENCE', font=font(22, True), fill='#8ad1c8')
    d.text((35, 53), title, font=font(46, True), fill='white')
    image.save(path)


def speak():
    WAV.mkdir(exist_ok=True)
    narration = []
    for scene in SCENES:
        path = WAV / (scene['id'] + '.txt')
        path.write_text(scene['narration'], encoding='utf-8')
        wave = WAV / (scene['id'] + '.wav')
        if not wave.exists():
            run('powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(ROOT/'speak.ps1'),
                '-TextPath', str(path), '-WavePath', str(wave))
        scene['duration'] = probe(wave) + 1.2
        narration.append(f"## {scene['title']}\n\n{scene['narration']}\n")
        print(f"Voice {scene['id']}: {scene['duration']:.1f}s", flush=True)
    (ROOT / 'CHIEF_Narration.txt').write_text('\n'.join(narration), encoding='utf-8')


def srt_time(sec):
    ms = round(sec * 1000)
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    seconds, ms = divmod(ms, 1000)
    return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'


def subtitles():
    lines = []
    index, offset = 1, 0.0
    for scene in SCENES:
        sentences = re.split(r'(?<=[.!?])\s+', scene['narration'])
        sentences = [s.strip() for s in sentences if s.strip()]
        total_words = sum(len(s.split()) for s in sentences)
        duration = scene['duration'] - 1.2
        cursor = offset + 0.35
        for sentence in sentences:
            span = duration * len(sentence.split()) / total_words
            end = cursor + span
            # Split long sentences into readable two-line subtitle events.
            words = sentence.split()
            chunks = []
            while words:
                chunk = []
                while words and len(' '.join(chunk + [words[0]])) <= 72:
                    chunk.append(words.pop(0))
                if not chunk:
                    chunk.append(words.pop(0))
                chunks.append(' '.join(chunk))
            for j in range(0, len(chunks), 2):
                text = '\n'.join(chunks[j:j+2])
                part_start = cursor + span * j / len(chunks)
                part_end = cursor + span * min(j+2, len(chunks)) / len(chunks)
                lines.append(f'{index}\n{srt_time(part_start)} --> {srt_time(part_end)}\n{text}\n')
                index += 1
            cursor = end
        offset += scene['duration']
    (ROOT / 'CHIEF_Subtitles.srt').write_text('\n'.join(lines), encoding='utf-8')
    (ROOT / 'CHIEF_Storyboard.md').write_text(
        '# CHIEF video storyboard\n\n' + '\n'.join(
            f"- **{s['title']}** ({s['duration']:.0f}s): {s['mode']}; actions: {', '.join(s['actions']) or 'architecture diagram'}"
            for s in SCENES) + '\n', encoding='utf-8')


def wait_decision(page):
    page.locator('.hero-card, .chat-card, .timeline-card, .security-hero, .simulation-note').first.wait_for(timeout=25000)


def nav(page, label):
    page.locator('.nav-item').filter(has_text=label).click()
    if label == 'Overview':
        page.get_by_role('heading', name='Pune Employee Transport — Fleet Renewal').wait_for(timeout=15000)
    else:
        page.get_by_role('heading', name=label, exact=True).first.wait_for(timeout=15000)


def reset_scenario(page):
    if page.get_by_role('button', name='Reset simulation').count():
        page.get_by_role('button', name='Reset simulation').click()
        page.locator('.simulation-note').wait_for(timeout=15000)
    elif page.get_by_role('button', name='Reset scenarios').count():
        page.get_by_role('button', name='Reset scenarios').click()
        page.locator('.simulation-note').wait_for(timeout=15000)
    page.locator('.loading-line').wait_for(state='hidden', timeout=15000)


def action(page, code):
    if code == 'overview':
        nav(page, 'Overview')
        wait_decision(page)
        page.evaluate('window.scrollTo({top:0,behavior:"instant"})')
    elif code == 'switch_rollout':
        page.locator('select').first.select_option('rollout')
        page.locator('.hero-card').wait_for(timeout=25000)
    elif code == 'scroll_overview_mid':
        nav(page, 'Overview') if not page.locator('.hero-card').count() else None
        page.evaluate('window.scrollTo({top:650,behavior:"smooth"})')
    elif code == 'scroll_overview_bottom':
        nav(page, 'Overview') if not page.locator('.hero-card').count() else None
        page.evaluate('window.scrollTo({top:document.body.scrollHeight,behavior:"smooth"})')
    elif code == 'scroll_performance_bottom':
        page.evaluate('window.scrollTo({top:document.body.scrollHeight,behavior:"smooth"})')
    elif code == 'scroll_top':
        page.evaluate('window.scrollTo({top:0,behavior:"smooth"})')
    elif code == 'inspect_supplier_claim':
        page.get_by_role('button', name='Inspect supplier claim').click()
        page.get_by_role('dialog', name='Evidence details').wait_for(timeout=10000)
    elif code == 'evidence':
        nav(page, 'Evidence')
        page.locator('.evidence-item').first.wait_for(timeout=20000)
    elif code.startswith('open_'):
        category = code.removeprefix('open_')
        if category == 'chat':
            page.locator('.filter-row button').filter(has_text=re.compile('chat', re.I)).click()
        page.locator('.evidence-item').filter(has_text=category).first.click()
        page.get_by_role('dialog', name='Evidence details').wait_for(timeout=10000)
    elif code == 'evidence_all':
        page.get_by_role('button', name='All records').click()
    elif code == 'close_dialog':
        page.get_by_role('button', name='Close evidence').click()
    elif code == 'history':
        nav(page, 'Decision History')
        page.locator('.time-point').first.wait_for(timeout=20000)
    elif code.startswith('history_'):
        i = int(code.split('_')[1])-1
        page.locator('.time-point').nth(i).click()
        page.locator('.timeline-card').wait_for(timeout=20000)
    elif code == 'inspect_delivery':
        page.get_by_role('button', name='Inspect delivery').click()
        page.get_by_role('dialog', name='Evidence details').wait_for(timeout=10000)
    elif code == 'assistant':
        nav(page, 'AI Assistant')
        page.locator('.chat-card').wait_for(timeout=20000)
    elif code.startswith('ask_'):
        questions = {
            'booking': 'Are the 12 buses reserved?',
            'price': 'Why is the actual price increase higher?',
            'finance': 'Has Finance approved the quotation?',
            'owner': 'Who is responsible for the reservation?',
            'cutoff': 'What should we do before the cutoff?',
            'rejected': 'Why was the earlier email rejected?',
        }
        key = code.removeprefix('ask_')
        count = page.locator('.message.assistant').count()
        if key == 'unsupported':
            page.get_by_placeholder('Ask about this task...').fill('What is the weather tomorrow?')
            page.get_by_role('button', name='Send question').click()
        else:
            page.get_by_role('button', name=questions[key], exact=True).click()
        page.locator('.message.assistant').nth(count).wait_for(timeout=20000)
    elif code == 'gemini':
        page.get_by_role('button', name='Explain with Gemini').click()
        page.locator('.prose-result').wait_for(timeout=30000)
    elif code == 'scenario':
        nav(page, 'Scenario Analysis')
        page.locator('.simulation-note').wait_for(timeout=20000)
    elif code.startswith('sim_'):
        event = code.removeprefix('sim_')
        if event == 'reset':
            reset_scenario(page)
            return
        reset_scenario(page)
        labels = {
            'new_quote_revision': 'Supplier revises the quotation',
            'withdraw_quote': 'Supplier withdraws the quotation',
            'finance_approval': 'Finance approves this price',
            'vp_pause': 'Supplier contact is paused',
            'accepted_handoff': 'Responsibility is transferred',
            'valid_delivery': 'Booking confirmation arrives',
            'access_revocation': 'Viewer access is revoked',
            'duplicate_replay': 'An event is received twice',
        }
        page.get_by_role('button', name=labels[event], exact=True).click()
        if event == 'access_revocation':
            page.get_by_role('heading', name='Access unavailable').wait_for(timeout=20000)
        else:
            page.get_by_text('Scenario applied').wait_for(timeout=20000)
    elif code == 'security':
        nav(page, 'Security & Access')
    elif code == 'run_security':
        page.get_by_role('button', name='Run security checks').click()
        page.locator('.security-results').wait_for(timeout=20000)
    elif code == 'performance':
        nav(page, 'System Performance')
        page.get_by_text('Speed ↔ memory').wait_for(timeout=20000)
    elif code == 'settings':
        nav(page, 'Settings')
    elif code == 'theme_dark':
        page.get_by_role('button', name='Dark', exact=True).click()
    elif code == 'theme_light':
        page.get_by_role('button', name='Light', exact=True).click()
    else:
        raise ValueError(code)


def record():
    RAW.mkdir(exist_ok=True)
    browser_cache = ROOT / 'pw_browsers'
    recorder_binary = browser_cache / 'ffmpeg-1013' / 'ffmpeg-win64.exe'
    recorder_binary.parent.mkdir(parents=True, exist_ok=True)
    if not recorder_binary.exists():
        shutil.copy2(shutil.which('ffmpeg'), recorder_binary)
    os.environ['PLAYWRIGHT_BROWSERS_PATH'] = str(browser_cache)
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=str(CHROME), args=['--no-sandbox'])
        for scene in SCENES:
            if scene['mode'] != 'app':
                continue
            target = RAW / (scene['id'] + '.webm')
            if target.exists():
                print(f"Reusing {target.name}", flush=True)
                continue
            context = browser.new_context(viewport={'width': 1600, 'height': 900},
                                          record_video_dir=str(RAW),
                                          record_video_size={'width': 1600, 'height': 900},
                                          reduced_motion='reduce')
            page = context.new_page()
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(URL, wait_until='domcontentloaded', timeout=25000)
            page.locator('.hero-card').wait_for(timeout=30000)
            # Read-only title and selected environment are visible before recording actions.
            start = time.monotonic()
            actions = scene['actions']
            for i, item in enumerate(actions):
                due = scene['duration'] * (i + 0.4) / (len(actions) + 0.8)
                time.sleep(max(0, due - (time.monotonic() - start)))
                action(page, item)
                if page.locator('.error').count():
                    raise RuntimeError(f"Application error in {scene['id']} after {item}: " + page.locator('.error').inner_text())
            time.sleep(max(0, scene['duration'] - (time.monotonic() - start)))
            if scene['id'] == '01_intro':
                page.screenshot(path=str(ROOT / 'CHIEF_Thumbnail.png'))
            video = page.video
            page.close()
            context.close()
            shutil.move(video.path(), target)
            print(f"Recorded {scene['id']}: {probe(target):.1f}s", flush=True)
        browser.close()
    if errors:
        raise RuntimeError('Browser console errors: ' + '; '.join(errors[:5]))


def render():
    SEGMENTS.mkdir(exist_ok=True)
    concat = []
    for scene in SCENES:
        segment = SEGMENTS / (scene['id'] + '.mp4')
        if segment.exists():
            concat.append(segment)
            continue
        duration = scene['duration']
        chapter = ROOT / f"chapter_{scene['id']}.png"
        chapter_card(scene['title'], chapter)
        source = ROOT / 'CHIEF_Technical_Architecture.png' if scene['mode'] == 'diagram' else RAW / (scene['id'] + '.webm')
        if scene['mode'] == 'diagram':
            inputs = ['-loop', '1', '-framerate', '30', '-i', str(source)]
        else:
            inputs = ['-i', str(source)]
        run('ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *inputs,
            '-i', str(chapter), '-i', str(WAV / (scene['id'] + '.wav')),
            '-filter_complex',
            '[0:v]scale=1920:1080:flags=lanczos,fps=30,tpad=stop_mode=clone:stop_duration=5,format=yuv420p[base];'
            '[base][1:v]overlay=38:32:enable=\'between(t,0,3.5)\'[v];'
            f'[2:a]apad,atrim=duration={duration:.3f}[a]',
            '-map', '[v]', '-map', '[a]', '-t', f'{duration:.3f}',
            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
            '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', str(segment))
        concat.append(segment)
        print(f"Rendered {segment.name}", flush=True)
    listing = ROOT / 'concat.txt'
    listing.write_text('\n'.join("file '" + p.as_posix() + "'" for p in concat), encoding='utf-8')
    run('ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0',
        '-i', str(listing), '-i', str(ROOT/'CHIEF_Subtitles.srt'),
        '-map', '0:v', '-map', '0:a', '-map', '1:s', '-c:v', 'copy', '-c:a', 'copy',
        '-c:s', 'mov_text', '-movflags', '+faststart', '-metadata',
        'title=CHIEF - Enterprise Decision Intelligence', str(ROOT/'CHIEF_Product_Demo.mp4'))


def main():
    graphics()
    speak()
    subtitles()
    print(f"Narration total: {sum(s['duration'] for s in SCENES)/60:.1f} minutes", flush=True)
    record()
    render()
    print('Completed:', ROOT / 'CHIEF_Product_Demo.mp4', flush=True)


if __name__ == '__main__':
    main()
