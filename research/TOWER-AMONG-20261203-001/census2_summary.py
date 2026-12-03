"""census2_summary.py: tallies of the two-neighbour censuses (census2.py).  TOWER-AMONG-20261203-001.
Usage: census2_summary.py FILE.jsonl ..."""
import sys, json
from collections import Counter


def label(d):
    if not d['kept beside P6']:
        return 'refused beside P6 together'
    if 'refused' in d['alone']:
        return 'kept together though one is refused alone (not read)'
    if not d.get('next layer faithful'):
        return 'next layer broken'
    out = 'next layer complete'
    if d.get('end: strict core with neighbours'):
        out += ', strict core using a neighbour'
    if d.get('end: restricts readings'):
        out += ', readings restricted'
    return out


if __name__ == '__main__':
    for path in sys.argv[1:]:
        rows = [json.loads(l) for l in open(path)]
        c = Counter()
        for d in rows:
            c[(tuple(sorted(d['alone'])), label(d))] += 1
        print('==', path, len(rows))
        for k, v in sorted(c.items()):
            print(v, k)
