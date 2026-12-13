"""Compare protected participant files with the original ZIP without reading checks as answers."""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / 'WorkElate-Both-Participants.zip'
PROJECT = ROOT / 'Renewal'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify():
    with zipfile.ZipFile(ARCHIVE) as archive:
        entries = [n for n in archive.namelist()
                   if n.startswith('WorkElate-Both-Participants/Renewal/') and not n.endswith('/')]
        protected = [n for n in entries if '/data/' in n or n.endswith((
            '/check.py', '/GUIDE.md', '/README.md', '/PUNE-CASE.md',
            '/STORY.md', '/WorkElate-The-5pm-Decision.pdf'))]
        files = []
        for entry in protected:
            relative = entry.split('/Renewal/', 1)[1]
            target = PROJECT / relative
            expected = sha(archive.read(entry))
            actual = sha(target.read_bytes()) if target.is_file() else None
            files.append(dict(path=relative, archive_sha256=expected,
                              workspace_sha256=actual, match=expected == actual))
    return dict(archive_sha256=sha(ARCHIVE.read_bytes()), protected_count=len(files),
                all_match=all(item['match'] for item in files),
                ps1_extracted=(ROOT / 'Mira').exists(), files=files)


if __name__ == '__main__':
    report = verify()
    target = PROJECT / 'docs' / 'ARCHIVE-VERIFICATION.json'
    target.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'files'}))
    if not report['all_match'] or report['ps1_extracted']:
        raise SystemExit(1)
