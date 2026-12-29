"""Re-evaluate recorded route preferences without GPU, map or image files."""
import json
from pathlib import Path
from collections import Counter
from .gate import choose


def replay():
    result = Counter()
    records = json.loads(Path(__file__).with_name('records.json').read_text())
    for case in records:
        result['missions'] += 1
        result['arrived'] += int(case['arrived'])
        for decision in case['decisions']:
            index, status = choose(decision['rows'],decision['baseline'],
                                   decision['reply'],decision['sequence'],decision['elapsed'])
            if (index,status)!=(decision['selected'],decision['status']):
                raise ValueError(f"Decision mismatch in {case['name']}")
            result[status] += 1
            result['reviews'] += 1
    return dict(result)


if __name__ == '__main__':
    print(json.dumps(replay(),indent=2))
