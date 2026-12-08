"""Read the sixteen censuses of the two-constituents study by the frozen instrument.

A credited closing joins the constituents when its measured originals include a name of A other than 4
(originals 0 to 46) and a name of B other than 4 (originals 48 to 93). A credited output's constituent is
A, B or both by its reading's originals (4 and separator 47 say neither). A cross write is an accepted old
write on two credited outputs, earlier than it, of different single constituents. Every depth-two (or
deeper) credit that joins the constituents gets the independent exact check of the regrade study.
Not frozen, added after the first rows: old writes on any two earlier credited outputs, whatever their constituent;
and cross writes by reading, where an output counts for a constituent if any one of its readings lies in that
constituent alone (the frozen count tags an output by the union of its readings).
Run from the repository root:
  .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/analyse.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/OWN-OUTPUT-JOINS-20261208-001'))
from regrade import independent   # noqa: E402

V = 94
A = set(range(47)) - {4}
B = set(range(48, 94))


def tags(names):
    t = set()
    if any(o in A for o in names):
        t.add('A')
    if any(o in B for o in names):
        t.add('B')
    return frozenset(t)


def tape_reading(arm, seed):
    tape = json.loads((HERE / f'tapes/{arm}_s{seed}.json').read_text())
    path = HERE / f'census/{arm}_s{seed}.json'
    if not path.exists():
        return {'arm': arm, 'seed': seed, 'read': False}
    c = json.loads(path.read_text())
    births = c['births']
    complete = c.get('complete', births == len(tape['accepted']))
    names = c['windows'][-1]['names'] if c['windows'] else None
    upper = [tuple(k) for k, _ in tape['accepted']]
    on_originals = [k for k in upper[:births] if max(k) < V]
    credits = sorted(c['closings'], key=lambda r: r['birth'])
    by_birth = defaultdict(list)
    for r in credits:
        by_birth[r['birth']].append(r)
    out_tags = defaultdict(set)
    cross, cross_births, on_two, cross_reading = 0, [], 0, 0
    read_tags = defaultdict(set)   # single-constituent tags of each output's separate readings
    depth = Counter()
    joining = Counter()
    output_kind = Counter()
    deep_joins = []
    for w in c['old_writes']:
        b, knot = w[0], w[1]
        singles = {next(iter(out_tags[v])) for v in knot if len(out_tags.get(v, ())) == 1}
        if sum(v in out_tags for v in knot) >= 2:
            on_two += 1
        if any(a != b_ and 'A' in read_tags[a] and 'B' in read_tags[b_] for a in knot for b_ in knot):
            cross_reading += 1
        if singles == {'A', 'B'}:
            cross += 1
            cross_births.append(b)
        for r in by_birth.get(b, []):
            orig = [o for o in r['axes'] if o < V]
            t = tags(orig)
            depth[r['depth']] += 1
            if t == {'A', 'B'}:
                joining[r['depth']] += 1
                if r['depth'] >= 2:
                    before = [tuple(k) for k in tape['base']] + upper[:b - 1]
                    chk = independent(before, upper[b - 1], r['axes'], r['word'], r['causes'])
                    deep_joins.append({**r, 'check': chk})
            out_tags[r['free']] |= set(t)
            if len(t) == 1:
                read_tags[r['free']] |= set(t)
    for v, t in out_tags.items():
        output_kind['both' if len(t) == 2 else (next(iter(t)) if t else 'neither')] += 1
    return {'arm': arm, 'seed': seed, 'read': True, 'births_read': births, 'complete': complete, 'names': names,
            'old_writes': len(c['old_writes']), 'credits_by_depth': dict(sorted(depth.items())),
            'joining_by_depth': dict(sorted(joining.items())), 'outputs_by_constituent': dict(output_kind),
            'cross_writes': cross, 'first_cross_births': cross_births[:5], 'writes_on_two_outputs': on_two,
            'cross_writes_by_reading': cross_reading,
            'upper_knots_on_originals': len(on_originals),
            'of_them_on_both_constituents': sum(tags(k) == {'A', 'B'} for k in on_originals),
            'deep_joining_credits': deep_joins,
            'seconds': c['windows'][-1]['seconds'] if c['windows'] else None}


def main():
    tapes = [tape_reading(arm, s) for arm in ('open', 'closed') for s in range(1, 9)]
    arms = {}
    for arm in ('open', 'closed'):
        ts = [t for t in tapes if t['arm'] == arm and t['read']]
        sm = lambda key: sum(t[key] for t in ts)   # noqa: E731
        ck = lambda key: dict(sorted(sum((Counter(t[key]) for t in ts), Counter()).items()))   # noqa: E731
        cross = sm('cross_writes')
        deep = [d for t in ts for d in t['deep_joining_credits']]
        passed = [d for d in deep if d['check']['passes']]
        verdict = ('a first depth two on this lower at the reader\'s standard (frozen rule; see deep_checks for four-to-three)' if passed else
                   'no such join within the reach read' if cross >= 100 else 'undecided (fewer than 100 cross writes)')
        arms[arm] = {'tapes_read': len(ts), 'complete': sum(t['complete'] for t in ts),
                     'births_read': [t['births_read'] for t in ts], 'names': [t['names'] for t in ts],
                     'old_writes': sm('old_writes'), 'credits_by_depth': ck('credits_by_depth'),
                     'joining_by_depth': ck('joining_by_depth'), 'outputs_by_constituent': ck('outputs_by_constituent'),
                     'cross_writes': cross, 'writes_on_two_outputs': sm('writes_on_two_outputs'),
                     'cross_writes_by_reading': sm('cross_writes_by_reading'),
                     'upper_knots_on_originals': sm('upper_knots_on_originals'),
                     'of_them_on_both_constituents': sm('of_them_on_both_constituents'),
                     'deep_joining_credits': len(deep), 'passing_independent_check': len(passed), 'verdict': verdict}
    out = {'arms': arms, 'tapes': tapes}
    (HERE / 'analysis.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    print(json.dumps(arms, indent=1, default=list))


if __name__ == '__main__':
    main()
