"""B394 end to end on native rows: can a native (0, 2) reading on (a, b, c, d) be passed through two newly born names?

Rows: the 16-to-12 study's exact census rows of class (0, 2) (sets (a, b, c, d) that the write (a, b, t) took from 16 words
to 12, missing a = b with c = d; the tied pair is (c, d)).

Part A (every row, no plant). On the stage P before the write, for each value v of c = d, the names forced under
a = b = 0 and c = d = v; each knot (x, y, t) on the write's third whose x and y are both forced to 1 carries the premise
"a = b = 0 and c = d = v force t = 0" through one knot. A row is carried by one knot for both values, for one, or for none.

Part B (rows, plant). On the stage just after the write, with fresh names h and k, for each role (the copy through c with d
the closing's third, or through d with c) and each u with (c, u) held:
  1. (c, u, h): a held pair and a fresh name;
  2. (c, h, k): a held pair and a fresh name;
  3. (d, h, k): the held pair (h, k) and the old third d.
Each write's verdict is the archived gate's, one write at a time: refused when its laws form a bad fan; a write with a fresh
name is otherwise accepted; an old write is accepted when the whole stage stays faithful (`growth.faithful`). The target
(a, b, h, k) is read after writes 2 and 3 (16 words, then 12 missing a = b with h = k, every part free).
For each legal copy:
  - the deletion table: each knot of the final stage removed alone, and which of the target's two pairs return;
  - the first test: delete (a, b, t), and the target's words return; reimpose the row's 12 allowed words on (a, b, c, d) alone,
    and they go again; reimpose only the row's all-equal pair, and only the target's matching goes;
  - the second test (B394's own): for each one-pair implied knot Q on (a, b, x, y) with (x, y, t) a carrier from Part A:
    deleting (a, b, t), and separately (x, y, t), each restores all four words; reimposing Q's 14 words alone removes them;
    deleting the closing restores them with Q intact.

Run from the repository root:
  .venv/bin/python -B research/COPY-UP-20261208-001/copyup.py STAGE OUT [--rows all|unheld|held|one-one]
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import argparse
import gzip
import json
import sys
import time

from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402
FLIP = str.maketrans('01', '10')


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def nae(k):
    return [[v + 1 for v in k], [-(v + 1) for v in k]]


def signed(miss):
    reps = sorted({min(w, w.translate(FLIP)) for w in miss})
    return tuple(sorted(min(w.count('1'), 4 - w.count('1')) for w in reps))


def solver(knots, extra=()):
    s = Cadical195()
    for k in knots:
        for c in nae(k):
            s.add_clause(c)
    for c in extra:
        s.add_clause(c)
    return s


def missing(s, S, ass=()):
    return [''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if not s.solve(assumptions=list(ass) + [lit(v, b) for v, b in zip(S, w)])]


def parts_free(s, S):
    return all(not missing(s, [v for v in S if v != u]) for u in S)


def forbid(S, words):
    """Clauses removing each word on S."""
    return [[-lit(v, int(b)) for v, b in zip(S, w)] for w in words]


def load_stage(path):
    if path.endswith('.json.gz'):
        h = json.loads(gzip.decompress((ROOT / path).read_bytes()))
        return [tuple(sorted(k)) for k in h['start']], [tuple(k) for k in h['accepted']]
    sys.path.insert(0, str(ROOT / 'research/READER-GUARD-20261208-001'))
    from guard import load
    V, base, upper = load(ROOT / path)
    return [tuple(sorted(k)) for k in base], [tuple(sorted(k)) for k in upper]


def gate(knots, t, fresh):
    """The archived gate for one write t added to knots (cadence one): (accepted, reason)."""
    held = growth.Held([tuple(sorted(k)) for k in knots])
    held.add(tuple(sorted(t)))
    if held.bad_fan([tuple(sorted(t))]):
        return False, 'three_held_laws'
    if fresh:
        return True, 'fresh'
    ok = growth.faithful([tuple(sorted(k)) for k in knots] + [tuple(sorted(t))])
    return ok, 'word_scan'


def part_a(P, row):
    a, b = row['pair']; t = row['third']
    c, d = [v for v in row['set'] if v not in (a, b)]
    s = solver(P)
    out = {}
    for v in (0, 1):
        ass = [lit(a, 0), lit(b, 0), lit(c, v), lit(d, v)]
        assert s.solve(assumptions=ass)
        assert not s.solve(assumptions=ass + [lit(t, 1)]), 'premise does not hold'
        carriers = []
        for k in P:
            if t in k:
                x, y = [w for w in k if w != t]
                if not s.solve(assumptions=ass + [lit(x, 0)]) and not s.solve(assumptions=ass + [lit(y, 0)]):
                    carriers.append([x, y])
        out[v] = carriers
    s.delete()
    both = [k for k in out[0] if k in out[1]]
    kind = 'both values' if both else ('one value' if out[0] or out[1] else 'none')
    return {'carriers_0': out[0], 'carriers_1': out[1], 'one_knot_carries': kind, 'both': both}


def plant(P, row, n):
    """Every plant on the stage after the write; P includes the write."""
    a, b = row['pair']
    c0, d0 = [v for v in row['set'] if v not in (a, b)]
    held_pairs = {frozenset(p) for k in P for p in combinations(k, 2)}
    out = []
    h, k_ = n, n + 1
    for c, d in ((c0, d0), (d0, c0)):
        us = sorted({u for kk in P if c in kk for u in kk if u != c})
        for u in us:
            rec = {'copy_through': c, 'third': d, 'u': u}
            w1, w2, w3 = tuple(sorted((c, u, h))), tuple(sorted((c, h, k_))), tuple(sorted((d, h, k_)))
            ok1, r1 = gate(P, w1, True)
            rec['write1'] = [ok1, r1]
            if not ok1:
                out.append(rec); continue
            ok2, r2 = gate(P + [w1], w2, True)
            rec['write2'] = [ok2, r2]
            if not ok2:
                out.append(rec); continue
            s2 = solver(P + [w1, w2]); T = sorted((a, b, h, k_))
            rec['target_words_before_closing'] = 16 - len(missing(s2, T)); s2.delete()
            ok3, r3 = gate(P + [w1, w2], w3, False)
            rec['write3'] = [ok3, r3]
            rec['tied_pair_in_a_knot'] = frozenset((c, d)) in held_pairs
            if ok3:
                F = P + [w1, w2, w3]
                s3 = solver(F)
                m = missing(s3, T)
                rec['target_missing'] = m; rec['target_class'] = list(signed(m)) if m else None
                rec['target_parts_free'] = parts_free(s3, T)
                s3.delete()
                rec['legal'] = True
            else:
                rec['legal'] = False
            out.append(rec)
    return out


def tests(P_before, write, row, copy, carriers):
    """The deletion table and the two tests on one legal copy."""
    a, b = row['pair']; t = row['third']
    c, d, u = copy['copy_through'], copy['third'], copy['u']
    n = 1 + max(max(k) for k in P_before + [write])
    h, k_ = n, n + 1
    w1, w2, w3 = tuple(sorted((c, u, h))), tuple(sorted((c, h, k_))), tuple(sorted((d, h, k_)))
    F = P_before + [write, w1, w2, w3]
    T = sorted((a, b, h, k_))
    target = sorted(copy['target_missing'])
    pairs = sorted({min(w, w.translate(FLIP)) for w in target})
    # deletion table with activation literals
    s = Cadical195(); base = 2 * n + 10
    for i, kk in enumerate(F):
        sel = base + i
        for cl in nae(kk):
            s.add_clause(cl + [-sel])
    act = [base + i for i in range(len(F))]
    table = Counter(); restoring = []
    for i, kk in enumerate(F):
        m = set(missing(s, T, [x for j, x in enumerate(act) if j != i]))
        back = tuple(p for p in pairs if p not in m)
        table[len(back)] += 1
        if back:
            restoring.append([list(kk), list(back)])
    s.delete()
    res = {'deletion_restores': dict(table), 'restoring_knots': restoring}
    row_set = row['set']; row_missing = row['missing_after']
    no_write = P_before + [w1, w2, w3]
    s = solver(no_write); m = missing(s, T); s.delete()
    res['first_delete_write_restores_all'] = not m
    s = solver(no_write, forbid(row_set, row_missing)); m = sorted(missing(s, T)); s.delete()
    res['first_reimpose_row_removes_them'] = m == target
    alleq = [w for w in row_missing if w in ('0000', '1111')]
    s = solver(no_write, forbid(row_set, alleq)); m = sorted(missing(s, T)); s.delete()
    res['half_reimpose_removes'] = m
    # the second test, B394's own
    second = []
    for x, y in carriers:
        Q = sorted((a, b, x, y))
        sQ = solver(P_before + [write]); qm = missing(sQ, Q); qfree = parts_free(sQ, Q); sQ.delete()
        if len(qm) != 2 or not qfree:
            second.append({'Q': Q, 'one_pair_implied_knot': False, 'missing': qm}); continue
        car = tuple(sorted((x, y, t)))
        r = {'Q': Q, 'one_pair_implied_knot': True, 'missing': qm}
        for lab, drop in (('delete_write', tuple(sorted(write))), ('delete_carrier', car)):
            G = [kk for kk in F if tuple(sorted(kk)) != drop]
            s = solver(G); r[lab + '_restores_all'] = not missing(s, T); s.delete()
        G = [kk for kk in F if tuple(sorted(kk)) not in (tuple(sorted(write)), car)]
        s = solver(G, forbid(Q, qm)); r['reimpose_Q_alone_removes'] = sorted(missing(s, T)) == target; s.delete()
        G = [kk for kk in F if tuple(sorted(kk)) != w3]
        s = solver(G); r['delete_closing_restores'] = not missing(s, T); s.delete()
        r['b394'] = all(r[k] for k in ('delete_write_restores_all', 'delete_carrier_restores_all', 'reimpose_Q_alone_removes', 'delete_closing_restores'))
        second.append(r)
    res['second'] = second
    res['b394_end_to_end'] = any(r.get('b394') for r in second)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage'); ap.add_argument('out'); ap.add_argument('--rows', default='all')
    a = ap.parse_args()
    t0 = time.time()
    name = Path(a.out).name
    ex = json.loads((ROOT / 'research/SIXTEEN-TWELVE-20261208-001/exactness' / name).read_text())
    base, upper = load_stage(a.stage)
    results = []
    for row in ex['rows']:
        if not (row['pairs_before'] == 0 and row['pairs_after'] == 2):
            continue
        cls = signed(row['missing_after'])
        i = row['birth']; write = tuple(sorted(row['write']))
        P = base + upper[:i]
        c, d = [v for v in row['set'] if v not in row['pair']]
        held = any(c in k and d in k for k in P)
        kind = 'one-one' if cls == (1, 1) else ('held' if held else 'unheld')
        if a.rows != 'all' and kind != a.rows:
            continue
        rec = {'birth': i, 'write': list(write), 'set': row['set'], 'pair': row['pair'], 'third': row['third'], 'class': list(cls), 'kind': kind}
        if cls == (0, 2):
            rec['part_a'] = part_a(P, row)
        n = 1 + max(max(k) for k in P + [write])
        rec['plants'] = plant(P + [write], row, n)
        legal = [p for p in rec['plants'] if p.get('legal')]
        if cls == (0, 2):
            for p in legal:
                if p['target_class'] == [0, 2] and p['target_parts_free']:
                    carriers = [x for x in rec['part_a']['carriers_0'] + rec['part_a']['carriers_1']]
                    carriers = [list(x) for x in {tuple(x) for x in carriers}]
                    p['tests'] = tests(P, write, row, p, carriers)
        results.append(rec)
    summ = Counter()
    for r in results:
        summ[r['kind']] += 1
        legal = [p for p in r['plants'] if p.get('legal')]
        summ[r['kind'] + ' with a legal copy'] += bool(legal)
        summ[r['kind'] + ' with a (0,2) copy'] += any(p.get('target_class') == [0, 2] and p.get('target_parts_free') for p in legal)
        summ[r['kind'] + ' target keeps 16'] += any(p.get('target_missing') == [] for p in legal)
        summ[r['kind'] + ' b394 end to end'] += any(p.get('tests', {}).get('b394_end_to_end') for p in legal)
        if 'part_a' in r:
            summ['part A: ' + r['part_a']['one_knot_carries']] += 1
    res = {'stage': a.stage, 'rows': a.rows, 'summary': dict(summ), 'seconds': round(time.time() - t0, 1), 'results': results}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res) + '\n')
    print(a.stage, dict(summ), res['seconds'], 's')


if __name__ == '__main__':
    main()
