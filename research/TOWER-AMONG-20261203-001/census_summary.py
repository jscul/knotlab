"""census_summary.py: tallies of a single-chord census (census.py).  TOWER-AMONG-20261203-001.
A chord's kind is the groups of its three distinctions and, within shared groups, whether its members lie in one block
of the next layer down (the same base-3 digits above the last) or not.
Usage: census_summary.py FILE.jsonl"""
import sys, json
from collections import Counter


def kind(t, n):
    side = n // 3
    g = [x // side for x in t]
    shape = ''.join('ABCo'[min(x, 3)] for x in sorted(g))
    return shape


def outcome(d):
    if not d['kept by the gate beside P6^h']:
        return 'refused beside the tower'
    s = d['start']
    a = 'replaces %d law(s) at height h' % (d['h_laws'] - s['tower laws needed at the top']) if s['tower laws needed at the top'] < d['h_laws'] else 'replaces none at height h'
    if not d['grown stage faithful']:
        return a + '; breaks the next layer (' + d['grown stage refused because'] + ')'
    e = d['end']
    core = e.get('thinned, tower laws dropped first')
    b = 'next layer complete'
    if core:
        b += ', replaces %d law(s), strict core with the chord %s, through the gate %s' % (
            d['up_laws'] - e['tower laws needed at the top'], core['every knot needed'] and core['neighbours'] > 0,
            core.get('through the gate'))
    return a + '; ' + b


if __name__ == '__main__':
    L = [json.loads(l) for l in open(sys.argv[1])]
    meta = L[0]['meta']; rows = L[1:]
    h = meta['h']; n = 3 * 3 ** h
    print(meta)
    c = Counter(); ck = Counter()
    for d in rows:
        d['h_laws'] = 6 ** h; d['up_laws'] = 6 ** (h + 1)
        o = outcome(d)
        c[o] += 1; ck[(kind(d['chord'], n), o)] += 1
    for k, v in sorted(c.items()):
        print(v, k)
    print()
    for k, v in sorted(ck.items()):
        print(v, k)
