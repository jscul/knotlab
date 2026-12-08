"""How far is each old third from its paying pair in the known paid depth-two joins?

An old write puts a knot on a pair already held (the paying pair) with an old name as third. For every paid join (the 67
ladder joins that READER-GUARD-20261208-001 checked part by part, all valid, and the two archived paid joins at 47 and
139 originals, birth 10) the join's old writes are the joining write and its two part closings. For each, with the
stage before it, the paying pair is a pair of the knot held before the write (when more than one is held, every choice is
listed), and the steps are the least number of shared knots leading from the third to either name of the pair (1 when the
third already shares a knot with one of them). Two stages are read: the tape's own (as written) and the stage just
before the joining write with this knot left out (a lower bound: no order of the same knots can do better, since steps
only shrink as knots are added; the bound need not be met by any order). Joins whose lower and births up to the join are
the same history are counted once (the advisor found 18 rows of one supplied ten-birth history). The ancestry adds, for
each of the three writes, the earlier upper old writes holding a pair of its knot, read as written (the advisor's
example: a join whose two pairs were first held by old writes that are not part closings). For comparison, every old
write on each join's tape up to the join.
Run from the repository root: .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/steps.py
"""
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(tape_path):
    t = json.loads(Path(tape_path).read_text())
    if t.get('base'):
        base = [tuple(k) for k in t['base']]
    else:
        sys.path.insert(0, str(ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'))
        from sim import lower
        base = [tuple(k) for k in lower(t['lower'])]
    return t['lower'], base, [(tuple(k), kind) for k, kind in t['accepted']]


def neighbours(knots):
    nb = {}
    for k in knots:
        for a in k:
            nb.setdefault(a, set()).update(v for v in k if v != a)
    return nb


def steps(nb, z, pair, cap=12):
    """Least number of shared knots from z to either name of the pair (breadth first, up to cap)."""
    target = set(pair)
    seen, frontier = {z}, deque([(z, 0)])
    while frontier:
        v, d = frontier.popleft()
        if d >= cap:
            break
        for w in nb.get(v, ()):
            if w in target:
                return d + 1
            if w not in seen:
                seen.add(w)
                frontier.append((w, d + 1))
    return None


def held(knots):
    c = Counter()
    for k in knots:
        for p in combinations(sorted(k), 2):
            c[p] += 1
    return c


def write_steps(stage, knot):
    """Every reading of the knot as (paying pair, third) with the pair held on the stage, and the third's steps."""
    h, nb = held(stage), neighbours(stage)
    out = []
    for z in knot:
        pair = tuple(sorted(v for v in knot if v != z))
        if h[pair]:
            out.append({'pair': pair, 'third': z, 'held': h[pair], 'steps': steps(nb, z, pair)})
    return out


def one_join(name, base, upper, b, births):
    """b: the joining write's birth (1-based); births: the old writes to read (the joining write and its part closings)."""
    rows = []
    at_join = base + [k for k, _ in upper[:b - 1]]
    for i in births:
        knot = upper[i - 1][0]
        as_written = write_steps(base + [k for k, _ in upper[:i - 1]], knot)
        least = write_steps([k for k in at_join if k != knot], knot)
        rows.append({'birth': i, 'knot': knot, 'role': 'join' if i == b else 'part', 'as_written': as_written,
                     'least_over_orders': least})
    ancestry = set()
    for i in births:
        knot = upper[i - 1][0]
        pairs = set(combinations(knot, 2))
        for j, (k2, kind) in enumerate(upper[:i - 1], 1):
            if kind == 'old' and j not in births and pairs & set(combinations(k2, 2)):
                ancestry.add(j)
    anc = []
    for j in sorted(ancestry):
        knot = upper[j - 1][0]
        anc.append({'birth': j, 'knot': knot, 'as_written': write_steps(base + [k for k, _ in upper[:j - 1]], knot)})
    others = []
    for i, (knot, kind) in enumerate(upper[:b], 1):
        if kind == 'old' and i not in births:
            ws = write_steps(base + [k for k, _ in upper[:i - 1]], knot)
            others.append(min((w['steps'] or 99) for w in ws) if ws else None)
    return {'join': name, 'birth': b, 'writes': rows, 'ancestry': anc,
            'other_old_writes_min_steps': dict(Counter(others)),
            'history_key': hash((tuple(base), tuple(k for k, _ in upper[:b])))}


def best(ws):
    vals = [w['steps'] for w in ws if w['steps'] is not None]
    return min(vals) if vals else None


def main():
    joins = []
    guard = json.loads((ROOT / 'research/READER-GUARD-20261208-001/guard.json').read_text())
    for g in guard:
        if g['kind'] != 'ladder join' or not g['valid']:
            continue
        V, base, upper = load(ROOT / g['tape'])
        assert all(upper[p - 1][1] == 'old' for p in g['parents']) and upper[g['birth'] - 1][1] == 'old'
        joins.append(one_join(f"{g['tape']} birth {g['birth']}", base, upper, g['birth'], [*g['parents'], g['birth']]))
    sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
    import same_payer_replay as old
    for n, src in old.sources().items():
        base = [tuple(sorted(k)) for k in src.base]
        upper = [(tuple(sorted((*p, z))), 'fresh' if fresh else 'old') for p, z, fresh in src.tape]
        j = one_join(f'archive {n} birth 10', base, upper, 10, [4, 8, 10])
        for r, (p, z, fresh) in zip(j['writes'], [src.tape[3], src.tape[7], src.tape[9]]):
            r['archived_pair'], r['archived_third'] = tuple(sorted(p)), z
        joins.append(j)
    seen, distinct = set(), []
    for j in joins:
        if j['history_key'] not in seen:
            seen.add(j['history_key'])
            distinct.append(j)
        del j['history_key']
    summary = Counter()
    for j in distinct:
        worst_written = max(best(r['as_written']) or 99 for r in j['writes'])
        worst_least = max(best(r['least_over_orders']) or 99 for r in j['writes'])
        worst_anc = max([worst_written] + [best(r['as_written']) or 99 for r in j['ancestry']])
        j['most_steps_as_written'], j['most_steps_least'], j['most_steps_with_ancestry'] = worst_written, worst_least, worst_anc
        summary[('as_written', worst_written)] += 1
        summary[('least', worst_least)] += 1
        summary[('with_ancestry_as_written', worst_anc)] += 1
    per_write = Counter((r['role'], best(r['as_written'])) for j in distinct for r in j['writes'])
    others = Counter()
    for j in distinct:
        for k, v in j['other_old_writes_min_steps'].items():
            others[k] += v
    out = {'joins': len(joins), 'distinct_joins': len(distinct), 'most_steps_per_join': {f'{a} {b}': c for (a, b), c in sorted(summary.items())},
           'per_write_as_written': {f'{a} {b}': c for (a, b), c in sorted(per_write.items(), key=str)},
           'other_old_writes_min_steps': dict(sorted(others.items(), key=lambda x: (x[0] is None, x[0] or 0))),
           'rows': distinct}
    (HERE / 'steps.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    print(json.dumps({k: out[k] for k in ('joins', 'distinct_joins', 'most_steps_per_join', 'per_write_as_written',
                                           'other_old_writes_min_steps')}, indent=1))


if __name__ == '__main__':
    main()
