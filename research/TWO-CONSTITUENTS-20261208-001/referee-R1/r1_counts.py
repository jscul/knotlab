"""Referee R1, item 3: recount the study's tables from the stored census JSONs and tapes with own code.
Imports nothing of the authors'.  Run from the repository root:
  .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/referee-R1/r1_counts.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
V = 94
A = frozenset(range(0, 47)) - {4}
B = frozenset(range(48, 94))


def constituents(names):
    s = set()
    for o in names:
        if o in A:
            s.add('A')
        elif o in B:
            s.add('B')
    return frozenset(s)


def one_tape(arm, seed):
    tape = json.loads((STUDY / f'tapes/{arm}_s{seed}.json').read_text())
    cen = json.loads((STUDY / f'census/{arm}_s{seed}.json').read_text())
    acc = tape['accepted']
    assert cen['births'] == len(acc) == 1000 and cen.get('complete', True) and cen['windows'][-1]['births'] == 1000
    old_births = [i for i, (k, kind) in enumerate(acc, 1) if kind == 'old']
    assert [w[0] for w in cen['old_writes']] == old_births, 'census old writes are not the tape old writes'
    for w in cen['old_writes']:
        assert sorted(w[1]) == sorted(acc[w[0] - 1][0])
    rows = {}
    for r in cen['closings']:
        assert r['birth'] not in rows
        rows[r['birth']] = r
    # every credited old write has a row and vice versa
    assert {w[0] for w in cen['old_writes'] if w[3]} == set(rows)
    t = Counter()
    union_tag = {}               # output -> union of its readings' constituents (frozen)
    single_reading = defaultdict(set)   # output -> constituents of its single-constituent readings
    for w in cen['old_writes']:
        b, knot = w[0], w[1]
        outs = [v for v in knot if v in union_tag]
        if len(outs) >= 2:
            t['writes_on_two_outputs'] += 1
        singles = {next(iter(union_tag[v])) for v in outs if len(union_tag[v]) == 1}
        if {'A', 'B'} <= singles:
            t['cross_frozen'] += 1
        if any(x != y and 'A' in single_reading[x] and 'B' in single_reading[y] for x in knot for y in knot):
            t['cross_by_reading'] += 1
        r = rows.get(b)
        if r is None:
            continue
        orig = [o for o in r['axes'] if o < V]
        assert r['axes'][-1] == r['free'] >= V and all(o < V for o in r['axes'][:-1])
        c = constituents(orig)
        t[f"depth{r['depth']}"] += 1
        if c == {'A', 'B'}:
            t[f"join_depth{r['depth']}"] += 1
        if r['nominal_depth'] == 2:
            t['nominal2'] += 1
        union_tag[r['free']] = union_tag.get(r['free'], frozenset()) | c
        if len(c) == 1:
            single_reading[r['free']] |= c
        # strict sample
        if r['sibling'] is not None:
            t['strict_sampled'] += 1
            orig_op = any(v < V for v in r['operands'])
            if orig_op:
                t['strict_orig_operand'] += 1
                t['strict_orig_operand_sibling_fail'] += (not r['sibling'])
                t['strict_orig_operand_ftt_pass'] += bool(r['four_to_three'])
            else:
                t['strict_upper_operands'] += 1
                t['strict_upper_sibling_fail'] += (not r['sibling'])
                t['strict_upper_ftt_fail'] += (not r['four_to_three'])
                if r['held_before'] and r['four_to_three']:
                    t.setdefault('held_upper_pass_births', [])
                    t['held_upper_pass_births'].append(r['birth'])
    kinds = Counter('both' if len(v) == 2 else (next(iter(v)) if v else 'neither') for v in union_tag.values())
    on_orig = [k for k, _ in acc if max(k) < V]
    t['old_writes'] = len(cen['old_writes'])
    t['names'] = cen['windows'][-1]['names']
    t['outputs'] = dict(kinds)
    t['upper_on_originals'] = len(on_orig)
    t['upper_on_originals_both'] = sum(constituents(k) == {'A', 'B'} for k in on_orig)
    t['deep'] = [{'birth': r['birth'], 'depth': r['depth'], 'operands': r['operands'], 'free': r['free'], 'axes': r['axes'],
                  'word': r['word'], 'causes': r['causes'], 'held_before': r['held_before'],
                  'joins': constituents([o for o in r['axes'] if o < V]) == {'A', 'B'}}
                 for r in rows.values() if r['depth'] >= 2]
    return dict(t)


def main():
    out = {}
    for arm in ('open', 'closed'):
        tapes = {s: one_tape(arm, s) for s in range(1, 9)}
        tot = Counter()
        outs = Counter()
        for s, t in tapes.items():
            for k, v in t.items():
                if isinstance(v, int) and not isinstance(v, bool) and k != 'names':
                    tot[k] += v
            outs.update(t['outputs'])
        out[arm] = {'totals': dict(sorted(tot.items())), 'outputs': dict(outs),
                    'names': [tapes[s]['names'] for s in range(1, 9)],
                    'nominal2_per_tape': [tapes[s].get('nominal2', 0) for s in range(1, 9)],
                    'deep': {s: tapes[s]['deep'] for s in tapes if tapes[s]['deep']},
                    'held_upper_pass_births': {s: tapes[s].get('held_upper_pass_births') for s in tapes if tapes[s].get('held_upper_pass_births')}}
    (HERE / 'counts.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    print(json.dumps(out, indent=1, default=list))


if __name__ == '__main__':
    main()
