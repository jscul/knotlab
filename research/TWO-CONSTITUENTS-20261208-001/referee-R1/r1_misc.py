"""Referee R1, items 4-5: smaller claims of finding.md, with own code (r1_deep.py helpers only).
- are the two credited writes cross writes (frozen union tags; by reading)?
- does any earlier credit join the same two parts (causes covering both parents' causes, or the same operand pair)?
- held status of the other pairs of the seed-1 write; earlier credited readings of 115 and 116
- the strict-sample rows said to pass four-to-three on a held pair with an upper-born earlier third
- replication of the other readings of both writes: every pairing of earlier credited readings of two names of the
  write (aligned to force the same value, disjoint causes, agreeing on shared originals), each given the referee's
  exact check (full panel before, exactly the word and complement lost, each cause returning the word)
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/referee-R1/r1_misc.py
"""
from collections import defaultdict
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(HERE))
from r1_deep import V, one_shot, word_lits, flip, Stage   # noqa: E402

A = frozenset(range(47)) - {4}
B = frozenset(range(48, 94))


def cons(names):
    return frozenset(({'A'} if any(o in A for o in names) else set()) | ({'B'} if any(o in B for o in names) else set()))


def exact(before, after, axes, word, causes):
    pre, post = Stage(before), Stage(after)
    full, lost = True, []
    for m in range(1 << len(axes)):
        w = ''.join('1' if m >> i & 1 else '0' for i in range(len(axes)))
        L = word_lits(axes, w)
        full &= pre.sat(L)
        if not post.sat(L):
            lost.append(w)
    pre.close(); post.close()
    if not full:
        return 'not_full_before'
    if sorted(lost) != sorted({word, flip(word)}):
        return f'lost {len(lost)} words'
    if not all(one_shot([k for j, k in enumerate(after) if j != i], word_lits(axes, word)) for i in causes):
        return 'a cause does not return the word'
    return 'passes'


def readings(rows, name, before):
    out = []
    for r in rows:
        if r['free'] == name and r['birth'] < before:
            vals = {o: int(c) for o, c in zip(r['axes'][:-1], r['word'][:-1])}
            out.append({'birth': r['birth'], 'values': vals, 'forced': 1 - int(r['word'][-1]), 'causes': set(r['causes'])})
    return out


def main():
    out = {}
    for arm, seed, birth in (('closed', 1, 263), ('closed', 2, 106)):
        tape = json.loads((STUDY / f'tapes/{arm}_s{seed}.json').read_text())
        cen = json.loads((STUDY / f'census/{arm}_s{seed}.json').read_text())
        base = [tuple(k) for k in tape['base']]
        upper = [tuple(k) for k, _ in tape['accepted']]
        rows = sorted(cen['closings'], key=lambda r: r['birth'])
        me = next(r for r in rows if r['birth'] == birth)
        write = upper[birth - 1]
        union, single = defaultdict(frozenset), defaultdict(set)
        for r in rows:
            if r['birth'] >= birth:
                break
            c = cons([o for o in r['axes'] if o < V])
            union[r['free']] |= c
            if len(c) == 1:
                single[r['free']] |= c
        rec = {'write': list(write), 'union_tags': {str(v): sorted(union[v]) for v in write if v in union},
               'single_reading_tags': {str(v): sorted(single[v]) for v in write if v in single}}
        sing = {next(iter(union[v])) for v in write if len(union.get(v, ())) == 1}
        rec['cross_frozen'] = {'A', 'B'} <= sing
        rec['cross_by_reading'] = any(x != y and 'A' in single[x] and 'B' in single[y] for x in write for y in write)
        cs = set(me['causes'])
        rec['earlier_credit_with_same_operands'] = [r['birth'] for r in rows if r['birth'] < birth and set(r['operands']) == set(me['operands'])]
        rec['earlier_credit_covering_all_four_causes'] = [r['birth'] for r in rows if r['birth'] < birth and cs <= set(r['causes'])]
        before = base + upper[:birth - 1]
        after = before + [write]
        held = {}
        for x in write:
            for y in write:
                if x < y:
                    held[f'{x},{y}'] = [list(k) for k in before if x in k and y in k]
        rec['pairs_held'] = held
        rec['earlier_readings'] = {str(v): [r['birth'] for r in rows if r['free'] == v and r['birth'] < birth] for v in write}
        # other readings
        pair = set(me['operands'])
        tried = []
        for x in write:
            for y in write:
                if not x < y or {x, y} == pair:
                    continue
                z = next(v for v in write if v not in (x, y))
                for rx in readings(rows, x, birth):
                    for ry0 in readings(rows, y, birth):
                        ry = ry0 if ry0['forced'] == rx['forced'] else {**ry0, 'values': {o: 1 - v for o, v in ry0['values'].items()}, 'forced': 1 - ry0['forced']}
                        if rx['causes'] & ry['causes']:
                            continue
                        if any(rx['values'][o] != ry['values'][o] for o in set(rx['values']) & set(ry['values'])):
                            continue
                        vals = {**rx['values'], **ry['values']}
                        axes = sorted(vals) + [z]
                        word = ''.join(str(vals[o]) for o in sorted(vals)) + str(rx['forced'])
                        causes = sorted(rx['causes'] | ry['causes'])
                        tried.append({'operands': [x, y], 'free': z, 'parents': [rx['birth'], ry0['birth']],
                                      'axes': axes, 'word': word, 'causes': causes,
                                      'verdict': exact(before, after, axes, word, causes)})
        rec['other_readings'] = tried
        rec['other_readings_summary'] = {v: sum(t['verdict'] == v for t in tried) for v in sorted({t['verdict'] for t in tried})}
        out[f'{arm}_s{seed}_{birth}'] = rec
        print(json.dumps({k: v for k, v in rec.items() if k != 'other_readings'}), flush=True)
    # strict-sample rows with both operands upper-born, held before, passing four-to-three
    held_rows = {}
    for arm, seed in (('closed', 2), ('closed', 6), ('open', 1)):
        tape = json.loads((STUDY / f'tapes/{arm}_s{seed}.json').read_text())
        cen = json.loads((STUDY / f'census/{arm}_s{seed}.json').read_text())
        base = [tuple(k) for k in tape['base']]
        upper = [tuple(k) for k, _ in tape['accepted']]
        for r in cen['closings']:
            if r['sibling'] is not None and r['four_to_three'] and r['held_before'] and min(r['operands']) >= V:
                p, q = r['operands']
                ties = [list(k) for k in base + upper[:r['birth'] - 1] if p in k and q in k]
                held_rows[f"{arm}_s{seed}_{r['birth']}"] = {'operands': [p, q], 'ties': ties,
                                                           'thirds': [next(v for v in k if v not in (p, q)) for k in ties]}
    out['held_rows_passing_four_to_three'] = held_rows
    print(json.dumps(held_rows))
    (HERE / 'misc.json').write_text(json.dumps(out, indent=1, default=sorted) + '\n')


if __name__ == '__main__':
    main()
