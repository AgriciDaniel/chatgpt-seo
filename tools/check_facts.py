"""List ledger facts that are due for a new read. No network and no writes."""

import argparse
import json
from datetime import date, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
LEDGER = BASE / 'docs/facts-ledger.json'
FIELDS = {'id', 'fact', 'file', 'source', 'read_on', 'recheck_days'}


def load(path=LEDGER, base=BASE):
    facts = json.loads(Path(path).read_text())['facts']
    seen = set()
    for fact in facts:
        if set(fact) != FIELDS or fact['id'] in seen:
            raise ValueError(f"Invalid or repeated ledger entry: {fact.get('id')}")
        seen.add(fact['id'])
        date.fromisoformat(fact['read_on'])
        if type(fact['recheck_days']) is not int or not 0 < fact['recheck_days'] <= 365:
            raise ValueError(f"{fact['id']}: recheck_days must be 1 to 365")
        if not fact['source'].startswith('https://'):
            raise ValueError(f"{fact['id']}: source must be an HTTPS URL")
        if fact['source'] not in (Path(base) / fact['file']).read_text():
            raise ValueError(f"{fact['id']}: {fact['file']} does not link its source")
    return facts


def due(facts, today):
    return [x for x in facts if date.fromisoformat(x['read_on']) + timedelta(days=x['recheck_days']) <= today]


def report(items):
    lines = ['These facts passed their recheck date. Open each source, correct the file if needed,',
             'then set `read_on` in `docs/facts-ledger.json`.', '']
    lines += [f"- [ ] `{x['id']}` (read {x['read_on']}): {x['fact']} File: `{x['file']}`. Source: {x['source']}"
              for x in items]
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--today', type=date.fromisoformat, default=date.today(), help='ISO date, for testing')
    items = due(load(), parser.parse_args().today)
    if items:
        print(report(items))


if __name__ == '__main__':
    main()
