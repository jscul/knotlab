"""Group the previous all-age generator's rows by their actual outcome sizes."""
from collections import Counter
import json
from math import comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"SMALL-RETURNS-20261213-001/sources"))
from signatures import signatures


def table(s, active):
    grouped = set()
    for row in signatures(s, active):
        totals = Counter()
        for (loss, old, fresh, rest, _), count in row:
            totals[loss, old, fresh, rest] += count
        assert sum(totals.values()) == comb(s-6*active,2)
        grouped.add(tuple(sorted(totals.items())))
    print(s, active, len(grouped), file=sys.stderr, flush=True)
    return sorted(grouped)


if __name__ == "__main__":
    width = int(sys.argv[1])
    print(json.dumps([(n,p,table(n,p)) for n in range(6,width+1,2)
                      for p in (0,1) if n>8*p],separators=(",",":")))
