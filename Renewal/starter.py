"""Optional Python 3.9+ starter. Add your logic to prepare() and answer()."""
import argparse
import json
from pathlib import Path
from engine import Engine

TABLES = ['access', 'chat', 'documents', 'handoffs', 'mail', 'policy', 'reminders', 'signoffs', 'staff', 'tasks']
GROUPS = ['agreement', 'price', 'approval', 'followup', 'next']

def read(folder, name):
    with (folder / (name + ".jsonl")).open(encoding="utf-8") as records:
        for line in records:
            if line.strip():
                yield json.loads(line)

def prepare(tables):
    return Engine(tables)

def answer(question, context):
    return context.answer(question)

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, help="Directory containing questions.jsonl")
    cli.add_argument("--inspect", action="store_true", help="List counts and exit")
    cli.add_argument("--baseline", action="store_true", help="Use scan-based lookups")
    args = cli.parse_args()
    if args.inspect:
        for name in TABLES + ["questions"]:
            print(name, sum(1 for _ in read(args.folder, name)))
        print("Output fields", "q", *GROUPS)
        return
    tables = {name: list(read(args.folder, name)) for name in TABLES}
    context = Engine(tables, indexed=not args.baseline)
    for q in read(args.folder, "questions"):
        result = answer(q, context)
        print(json.dumps(dict(result, q=q["id"]), allow_nan=False))

if __name__ == "__main__":
    main()
