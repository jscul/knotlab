"""summarize_a.py: tables for half (a).  TOWER-AMONG-20261203-001.
Usage: summarize_a.py FILE.jsonl"""
import sys, json
from collections import defaultdict


def g(d, *ks, default=None):
    for k in ks:
        if not isinstance(d, dict) or k not in d:
            return default
        d = d[k]
    return d


def summarize(path):
    rows = [json.loads(l) for l in open(path)]
    cells = defaultdict(list)
    for d in rows:
        cells[(d['weighting'], d['b'], d['k'])].append(d)
    head = ('weighting', 'b', 'k', 'n', 'kept k', 'chords', 'start: law unneeded', 'start: nb in strict core',
            'start: restricts', 'faithful h+1', 'each', 'copy', 'layer', 'end: law unneeded',
            'end: nb in strict core (gate)', 'end: restricts states', 'end: restricts readings')
    lines = [' | '.join(head), ' | '.join('---' for _ in head)]
    for key in sorted(cells):
        L = cells[key]; n = len(L)
        def cnt(f):
            return sum(1 for d in L if f(d))
        def core_ok(d, part):
            c = g(d, part, 'thinned, tower laws dropped first')
            return bool(c) and c['neighbours'] > 0 and c['every knot needed']
        def core_gate(d, part):
            c = g(d, part, 'thinned, tower laws dropped first')
            return bool(c) and c['neighbours'] > 0 and c['every knot needed'] and c.get('through the gate')
        vals = [key[0], key[1], key[2], n,
                cnt(lambda d: len(d['neighbours']) == d['k']),
                round(sum(d['chords (all three distinctions in the tower)'] for d in L) / n, 2),
                cnt(lambda d: g(d, 'start', 'tower laws needed at the top', default=99) < 6 ** d['h']),
                cnt(lambda d: core_ok(d, 'start')),
                cnt(lambda d: g(d, 'start', 'neighbours restrict the tower')),
                cnt(lambda d: d['grown stage faithful']),
                cnt(lambda d: g(d, 'growth', 'each', 'complete')),
                cnt(lambda d: g(d, 'growth', 'copy', 'complete')),
                cnt(lambda d: g(d, 'growth', 'layer', 'complete')),
                cnt(lambda d: g(d, 'end', 'tower laws needed at the top', default=10 ** 9) < 6 ** (d['h'] + 1)),
                '%d (%d)' % (cnt(lambda d: core_ok(d, 'end')), cnt(lambda d: core_gate(d, 'end'))),
                cnt(lambda d: g(d, 'end', 'neighbours restrict the tower')),
                cnt(lambda d: g(d, 'end', 'neighbours restrict the readings below the top'))]
        lines.append(' | '.join(str(v) for v in vals))
    return '\n'.join(lines)


if __name__ == '__main__':
    print(summarize(sys.argv[1]))
