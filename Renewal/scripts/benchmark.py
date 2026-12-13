"""Measure complete JSONL generation and a changed-question re-answer."""
import argparse
import copy
import json
import platform
import sys
import tempfile
import tracemalloc
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine import Engine
from starter import TABLES, read


def run(folder, indexed):
    tracemalloc.start()
    started = perf_counter()
    tables = {name: list(read(folder, name)) for name in TABLES}
    engine = Engine(tables, indexed=indexed)
    questions = list(read(folder, 'questions'))
    with tempfile.TemporaryFile(mode='w+', encoding='utf-8') as output:
        for question in questions:
            print(json.dumps(dict(q=question['id'], **engine.answer(question))), file=output)
        output.flush()
    elapsed = perf_counter() - started
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    opening_id = 'x29e267e6f08b' if '1000' == folder.parent.name else 'x3f117b2f2c07'
    question = next(q for q in questions if q['id'] == opening_id)
    task = engine.row('tasks', question['org'], question['task'])
    event = dict(id='benchmark-revoke', org=question['org'], room=task['room'],
                 viewer=question['viewer'], at=question['at'], state='revoke')
    changed = perf_counter()
    engine.apply_event('access', event)
    answer = engine.answer(question)
    update_ms = (perf_counter() - changed) * 1000
    assert all(value is None for value in answer.values())
    return dict(seconds=round(elapsed, 4), python_peak_mib=round(peak / 1048576, 3),
                update_ms=round(update_ms, 4), questions=len(questions))


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--size', choices=('1000', '10000', 'both'), default='both')
    args = cli.parse_args()
    print(json.dumps(dict(python=platform.python_version(), platform=platform.platform(),
                          processor=platform.processor(), memory='tracemalloc Python allocations')))
    for size in (('1000', '10000') if args.size == 'both' else (args.size,)):
        folder = ROOT / 'data' / size / 'renewal'
        for indexed in (False, True):
            print(json.dumps(dict(size=size, approach='indexed' if indexed else 'scan',
                                  **run(folder, indexed))), flush=True)


if __name__ == '__main__':
    main()
