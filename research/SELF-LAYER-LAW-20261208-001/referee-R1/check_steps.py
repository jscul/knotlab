"""Claim 5: the step count (steps.md, steps.json), recomputed with my own code.

Joins: READER-GUARD-20261208-001 guard.json rows of kind 'ladder join' marked valid (tapes read directly), plus the two
archived joins at 47 and 139 originals, birth 10. The 139 one I read from ALMOST-SURE-JOIN-SUPPLY ambient
actual_three_full.json.gz myself; the 47 one through RANDOM-UPPER-JOIN alternatives/same_payer_replay.sources(), run as a
black-box loader (as the study did), and cross-checked against the 139 file where they share names.
For each old write the steps are the partner-graph distance from its third to the nearer name of a held pair of its
knot (minimum over the held readings), on the stage just before it ('as written'), or on the stage just before the
joining write with that knot removed ('least'). A join's figure is the largest over its three writes (the joining
write and its two part closings); with ancestry, also over the earlier upper old writes whose knot shares a pair with
one of the three. Joins with the same base and the same births up to the join are merged.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/referee-R1/check_steps.py
"""
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
ANC_WIDE = []


def dist(knots, z, pair):
    nb = {}
    for k in knots:
        for a in k:
            nb.setdefault(a, set()).update(v for v in k if v != a)
    if z not in nb:
        return None
    seen, q = {z: 0}, deque([z])
    while q:
        v = q.popleft()
        for w in nb[v]:
            if w not in seen:
                seen[w] = seen[v] + 1
                if w in pair:
                    return seen[w]
                q.append(w)
    return None


def steps_of(stage, knot):
    held = {p for k in stage for p in combinations(sorted(k), 2)}
    vals = []
    for z in knot:
        pair = tuple(sorted(v for v in knot if v != z))
        if pair in held:
            d = dist(stage, z, set(pair))
            if d is not None:
                vals.append(d)
    return min(vals) if vals else None


def join_figures(base, upper, b, parents):
    """upper: list of (sorted knot, kind). Returns (as_written, least, with_ancestry, per-write as written)."""
    three = [*parents, b]
    pre_join = base + [k for k, _ in upper[:b - 1]]
    written, least = [], []
    for i in three:
        knot = upper[i - 1][0]
        written.append(steps_of(base + [k for k, _ in upper[:i - 1]], knot))
        least.append(steps_of([k for k in pre_join if k != knot], knot))
    anc_set, anc_wide = set(), set()
    for i in three:
        pairs_i = set(combinations(upper[i - 1][0], 2))
        for j in range(1, b):
            k2, kind = upper[j - 1]
            if kind == 'old' and j not in three and pairs_i & set(combinations(k2, 2)):
                anc_wide.add(j)          # any earlier-than-the-join old write sharing a pair (a wider reading)
                if j < i:
                    anc_set.add(j)       # earlier than the write itself (the study's reading)
    anc = [steps_of(base + [k for k, _ in upper[:j - 1]], upper[j - 1][0]) for j in sorted(anc_set)]
    ANC_WIDE.append(max([0] + [x if x is not None else 99 for x in
                               (steps_of(base + [k for k, _ in upper[:j - 1]], upper[j - 1][0]) for j in anc_wide)]))
    w = max(x if x is not None else 99 for x in written)
    l_ = max(x if x is not None else 99 for x in least)
    a = max([w] + [x if x is not None else 99 for x in anc])
    return w, l_, a, written


def main():
    guard = json.loads((ROOT / 'research/READER-GUARD-20261208-001/guard.json').read_text())
    joins = []
    for g in guard:
        if g['kind'] != 'ladder join' or not g['valid']:
            continue
        t = json.loads((ROOT / g['tape']).read_text())
        base = [tuple(sorted(k)) for k in t['base']]
        upper = [(tuple(sorted(k)), kind) for k, kind in t['accepted']]
        assert upper[g['birth'] - 1][1] == 'old' and all(upper[p - 1][1] == 'old' for p in g['parents'])
        joins.append((g['tape'], g['birth'], base, upper, list(g['parents'])))
    n_ladder = len(joins)
    # archived 139 (own read)
    a = json.loads(gzip.decompress((ROOT / 'research/ALMOST-SURE-JOIN-SUPPLY-20261206-001/ambient/actual_three_full.json.gz')
                                   .read_bytes()))
    base139 = [tuple(sorted(k)) for k in a['lower']]
    up139 = [(tuple(sorted((*p, z))), 'fresh' if f else 'old') for p, z, f in a['physical_upper']]
    joins.append(('archive 139', 10, base139, up139, [4, 8]))
    # archived 47 (black-box loader)
    sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
    import same_payer_replay as spr
    src = spr.sources()[47]
    base47 = [tuple(sorted(k)) for k in src.base]
    up47 = [(tuple(sorted((*p, z))), 'fresh' if f else 'old') for p, z, f in src.tape]
    assert base47 == base139[:54]
    joins.append(('archive 47', 10, base47, up47, [4, 8]))
    seen, distinct = set(), []
    for j in joins:
        key = (tuple(j[2]), tuple(k for k, _ in j[3][:j[1]]))
        if key not in seen:
            seen.add(key)
            distinct.append(j)
    tab = {'as_written': Counter(), 'least': Counter(), 'with_ancestry': Counter()}
    per_write = Counter()
    rows = []
    for name, b, base, upper, parents in distinct:
        w, l_, an, written = join_figures(base, upper, b, parents)
        tab['as_written'][w] += 1
        tab['least'][l_] += 1
        tab['with_ancestry'][an] += 1
        for role, x in zip(('part', 'part', 'join'), written):
            per_write[(role, x)] += 1
        wide = max(w, ANC_WIDE[-1])
        tab.setdefault('with_wider_ancestry', Counter())[wide] += 1
        rows.append({'join': name, 'birth': b, 'as_written': w, 'least': l_, 'with_ancestry': an, 'with_wider': wide})
    # every other old write on each distinct join's tape up to the join, as written (steps.md: mode 3, up to 8)
    others = Counter()
    for name, b, base, upper, parents in distinct:
        for i in range(1, b + 1):
            if upper[i - 1][1] == 'old' and i not in (*parents, b):
                x = steps_of(base + [k for k, _ in upper[:i - 1]], upper[i - 1][0])
                others[x if x is not None else 'none'] += 1
    # the depth-three join: birth 22 on the 139 replay
    k22 = up139[21][0]
    d3 = {'knot': k22, 'kind': up139[21][1], 'as_written': steps_of(base139 + [k for k, _ in up139[:21]], k22)}
    # compare with the study's steps.json
    sj = json.loads((STUDY / 'steps.json').read_text())
    out = {'ladder_joins': n_ladder, 'joins': len(joins), 'distinct': len(distinct),
           'table': {k: dict(sorted(v.items())) for k, v in tab.items()},
           'within_four_with_ancestry': sum(v for k, v in tab['with_ancestry'].items() if k <= 4),
           'within_four_least': sum(v for k, v in tab['least'].items() if k <= 4),
           'per_write_as_written': {f'{r} {x}': c for (r, x), c in sorted(per_write.items(), key=str)},
           'depth_three_join_birth_22': d3,
           'other_old_writes': dict(sorted(others.items(), key=str)),
           'study_other_old_writes': sj['other_old_writes_min_steps'],
           'study': {k: sj[k] for k in ('joins', 'distinct_joins', 'most_steps_per_join')}, 'rows': rows}
    (HERE / 'check_steps.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'rows'}, indent=1, default=list))


if __name__ == '__main__':
    main()
