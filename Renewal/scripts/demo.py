"""Read-only evidence timeline for an opening renewal task."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine import Engine
from starter import TABLES, read


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('folder', type=Path)
    cli.add_argument('--question', help='Opening question ID; defaults to first valid question')
    args = cli.parse_args()
    engine = Engine({name: list(read(args.folder, name)) for name in TABLES})
    questions = list(read(args.folder, 'questions'))
    first = next((q for q in questions if q['id'] == args.question), None) if args.question else next(
        q for q in questions if engine.answer(q)['agreement'] is not None)
    if first is None:
        raise SystemExit('Question not found')
    related = sorted((q for q in questions if q['task'] == first['task']
                      and q['org'] == first['org'] and q['viewer'] == first['viewer']),
                     key=lambda q: q['at'])
    for q in related:
        a = engine.answer(q)
        if a['agreement'] is None:
            print(q['at'], q['id'], 'Access denied; all five groups null')
            continue
        print('\n' + q['at'] + ' | question ' + q['id'])
        print('Contract', a['agreement']['source'], 'riders', ', '.join(a['agreement']['riders']))
        print('Quote', a['price']['quote'], 'supplier email', a['price']['letter'])
        print('Annual INR', a['price']['annual'], 'increase INR', a['price']['increase'],
              'basis points', a['price']['bps'])
        print('Policy', a['approval']['policy'], 'finance', a['approval']['finance'],
              'VP', a['approval']['vp'], 'cleared', a['approval']['cleared'],
              'paused', a['approval']['paused'])
        print('Owner', a['followup']['owner'], 'handoff', a['followup']['handoff'],
              'state', a['followup']['state'], 'receipt', a['followup']['receipt'])
        print('Action', a['next']['action'], 'reminder', a['next']['reminder'],
              'ring', a['next']['ring'], 'ledger', a['next']['ledger'])
        if a['next']['action'] == 'request_hold':
            print('Supplier draft (simulation only): To', a['agreement']['desk'])
            print('HOLD ' + a['agreement']['lot'] + ' / Please confirm temporary capacity availability.')
    result = engine.answer(first)
    assert result == engine.answer(first)
    print('\nUnchanged replay: identical result; no reminder was written.')
    task = engine.row('tasks', first['org'], first['task'])
    revoke = dict(id='demo-revoke', org=first['org'], room=task['room'],
                  viewer=first['viewer'], at=first['at'], state='revoke')
    engine.apply_event('access', revoke)
    assert not engine.apply_event('access', dict(revoke))
    denied = engine.answer(first)
    assert all(v is None for v in denied.values())
    print('Duplicate revocation replay: ignored; viewer sees five null groups.')


if __name__ == '__main__':
    main()
