"""Create a source and results submission ZIP with an explicit safe allowlist."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT.parent / 'CHIEF-PS2-submission.zip'
FILES = [
    'engine.py', 'starter.py', 'product_api.py', 'product_ai.py',
    'check.py', 'requirements.txt', 'setup.ps1', 'start.ps1',
    '.env.example', '.gitignore', 'SUBMISSION.md', 'pilot.jsonl',
    'rollout.jsonl', 'frontend/package.json', 'frontend/package-lock.json',
    'frontend/tsconfig.json', 'frontend/vite.config.ts', 'frontend/index.html',
    'frontend/src/main.tsx', 'frontend/src/App.tsx', 'frontend/src/style.css',
    'scripts/benchmark.py', 'scripts/demo.py', 'scripts/gemini_smoke.py', 'scripts/verify_archive.py',
    'scripts/package.py', 'tests/test_engine.py', 'tests/test_product.py',
    'docs/ARCHITECTURE.md', 'docs/REQUIREMENTS.md', 'docs/SECURITY.md',
    'docs/BENCHMARKS.md', 'docs/DEMO.md', 'docs/METRICS.json',
    'docs/PRODUCT.md', 'docs/SCREEN_BY_SCREEN_GUIDE.md', 'docs/JUDGE_DEMO_SCRIPT.md',
]


def package():
    missing = [relative for relative in FILES if not (ROOT / relative).is_file()]
    if missing:
        raise ValueError('Missing submission files: ' + ', '.join(missing))
    with zipfile.ZipFile(DEST, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for relative in FILES:
            archive.write(ROOT / relative, 'CHIEF/' + relative)
    with zipfile.ZipFile(DEST) as archive:
        names = archive.namelist()
        forbidden = [name for name in names if name.endswith('/.env') or
                     '/node_modules/' in name or '/data/' in name or
                     '__pycache__' in name or 'Mira/' in name]
        if forbidden:
            raise ValueError('Forbidden submission files: ' + ', '.join(forbidden))
    return DEST, len(names)


if __name__ == '__main__':
    path, count = package()
    print(f'{path} ({count} files, {path.stat().st_size} bytes)')
