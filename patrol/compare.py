"""Replay recorded shortlist and model decisions. No network or model required."""
from collections import Counter
import json
from pathlib import Path
from .focus import shortlist
from .gate import choose


def replay():
    totals = Counter()
    for case in json.loads(Path(__file__).with_name('focused.json').read_text()):
        totals['missions'] += 1
        totals['arrived'] += int(case['arrived'])
        totals['contacts'] += int(case['contact_reported'])
        seq = 0
        for row in case['decisions']:
            full = row.get('all_rows', row['rows'])
            keep = shortlist(full)
            if keep != row['keep'] or row['selected'] >= len(keep):
                raise ValueError(case['name'])
            if len(keep) == 1:
                choice = (0, 'geometry')
            else:
                seq += 1
                if row['rows'] != [full[i] for i in keep]:
                    raise ValueError(case['name'])
                choice = choose(row['rows'], 0, row['reply'], seq, row['elapsed'])
                totals['calls'] += 1
            i, status = choice
            if choice != (row['selected'], row['status']) or keep[i] != row.get('original', 0):
                raise ValueError(case['name'])
            totals[status] += 1
    return dict(totals)


if __name__ == '__main__':
    print(json.dumps(replay(), indent=2))
