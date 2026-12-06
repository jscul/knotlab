"""Check each written triple of the globally least dead end in the full endpoint relation."""

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'GROWN-ORDER-20261206-001/clock_referee'))
from check_knots import check


def endpoint():
    certificate = json.loads((HERE.parent / 'referee/seed_exact.json').read_bytes())
    stop, = certificate['first_dead_classes']
    rows = [''.join(chr(ord('A') + v) for v in t) for t in stop['rows']]
    return [check(rows, row) for row in rows]


if __name__ == '__main__':
    print(json.dumps(endpoint(), indent=2))
