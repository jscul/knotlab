"""Referee R1 for COPY-UP-20261208-001: an independent end-to-end recomputation.

Own code throughout (own stage loader, own NAE encoding with Glucose4, own reading of words, own bad-fan test, own
tests). The only imports from the study's lineage are growth.faithful and growth.Held (the archived gate), allowed by the
brief; Held.bad_fan is used only as a cross-check of my own bad-fan test. Nothing is imported from copyup.py or control.py.

Words on a name list are written in increasing-name order, as in the study.

Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/COPY-UP-20261208-001/referee-R1/rcheck.py MODE ...
"""
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import sys
import time

from pysat.solvers import Glucose4

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth  # noqa: E402  (archived gate: faithful, Held only)

STAGES = {
    'A_c0.9_s%d' % s: 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s%d_b3000.json.gz' % s for s in (0, 2, 6, 8, 9, 10, 15, 16)}
STAGES.update({'A_c0.5_s%d' % s: 'research/ONE-LAW-CHANCE-20261208-001/histories/A_c0.5_s%d_b1200.json.gz' % s for s in range(8)})
STAGES.update({'l94_%s_s%d' % (a, s): 'research/MISSING-CELLS-20261208-001/tapes/l94_%s_s%d.json' % (a, s)
               for a in ('open', 'closed') for s in range(9, 17)})


def load(name):
    path = ROOT / STAGES[name]
    if path.name.endswith('.json.gz'):
        h = json.loads(gzip.decompress(path.read_bytes()))
        return [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]
    t = json.loads(path.read_text())
    assert t.get('base'), 'tape without base'
    return [tuple(sorted(k)) for k in t['base']], [tuple(sorted(k)) for k, _ in t['accepted']]


def rows_of(name):
    return json.loads((ROOT / 'research/SIXTEEN-TWELVE-20261208-001/exactness' / (name + '.json')).read_text())['rows']


class Sat:
    """NAE stage with optional removable knots and extra clauses."""

    def __init__(self, knots, extra=()):
        self.s = Glucose4()
        for k in knots:
            self.s.add_clause([v + 1 for v in k])
            self.s.add_clause([-(v + 1) for v in k])
        for c in extra:
            self.s.add_clause(list(c))

    def ok(self, vals):
        return self.s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in vals.items()])

    def missing(self, S):
        S = sorted(S)
        return sorted(''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if not self.ok(dict(zip(S, w))))

    def free(self, S):
        S = sorted(S)
        return all(not self.missing([v for v in S if v != x]) for x in S)

    def close(self):
        self.s.delete()


def miss(knots, S, extra=()):
    s = Sat(knots, extra); m = s.missing(S); s.close(); return m


def forbid_clauses(S, words):
    S = sorted(S)
    return [[-(v + 1) if b == '1' else (v + 1) for v, b in zip(S, w)] for w in words]


def my_bad_fan(knots, t):
    """Own test: do held knots (x,y,u),(x,y,v),(u,v,w), w not in {x,y}, occur with t among them? knots includes t."""
    fan = {}
    for k in knots:
        for i in range(3):
            p = tuple(sorted(k[:i] + k[i + 1:])); fan.setdefault(p, set()).add(k[i])
    on = {}
    for k in knots:
        for v in k:
            on.setdefault(v, []).append(k)
    for i in range(3):
        x, y = sorted(t[:i] + t[i + 1:]); z = t[i]
        # t = (x,y,z) is one of the two laws on (x,y)
        for v in fan[(x, y)]:
            if v != z and any(w not in (x, y) for w in fan.get(tuple(sorted((v, z))), ())):
                return True
        # t = (u,v,w) with u,v = x,y and w = z: need (p,q) with (p,q,x),(p,q,y) both held and z not in {p,q}
        for k in on[x]:
            p = tuple(sorted(a for a in k if a != x))
            if y in fan.get(p, ()) and z not in p:
                return True
    return False


def archived_bad_fan(knots_before, t):
    h = growth.Held([tuple(sorted(k)) for k in knots_before]); h.add(t); return h.bad_fan([t])


def target_class(m):
    """Signed class (lesser weights of the missing pairs), or None."""
    reps = sorted({min(w, w.translate(str.maketrans('01', '10'))) for w in m})
    return tuple(sorted(min(w.count('1'), 4 - w.count('1')) for w in reps))


def forced(s, base, x, val):
    """Is x forced to val under the assumptions base (base satisfiable)? A name already in base is forced to its value."""
    if x in base:
        return base[x] == val
    return not s.ok({**base, x: 1 - val})


def carriers(P, a, b, c, d, t):
    """Knots (x,y,t) of P with x = y forced to 1 - al under a = b = al, c = d = v, for each al, v."""
    s = Sat(P); out = {}
    for al, v in product((0, 1), repeat=2):
        base = {a: al, b: al, c: v, d: v}
        assert s.ok(base)
        assert t not in base
        prem = not s.ok({**base, t: 1 - al})   # premise: t forced to al
        lst = []
        for k in P:
            if t in k:
                x, y = [w for w in k if w != t]
                if forced(s, base, x, 1 - al) and forced(s, base, y, 1 - al):
                    lst.append((x, y))
        out[(al, v)] = (prem, lst)
    s.close(); return out


def six_name(knots, a, b, c, d, x, y):
    """Does the stage imply 'a = b = al and c = d = v force x = y = 1 - al' for all al, v (with the premise satisfiable)?"""
    s = Sat(knots); res = {}
    for al, v in product((0, 1), repeat=2):
        base = {a: al, b: al, c: v, d: v}
        res[f'{al}{v}'] = (s.ok(base), forced(s, base, x, 1 - al) and forced(s, base, y, 1 - al))
    s.close(); return res


def recheck_row(name, base, upper, row, all_copies=True, faithful_checks=1, verbose=True):
    rep = {'stage': name, 'birth': row['birth'], 'set': row['set']}
    i = row['birth']; write = tuple(sorted(row['write']))
    a, b = row['pair']; t = row['third']
    assert tuple(sorted((a, b, t))) == write
    c, d = [v for v in row['set'] if v not in (a, b)]
    S = sorted(row['set'])
    P = base + upper[:i]
    rep['write_is_upper_i'] = upper[i] == write
    names_P = {v for k in P for v in k}
    rep['write_old'] = all(v in names_P for v in write)
    rep['row_before'] = miss(P, S)
    s = Sat(P + [write]); rep['row_after'] = s.missing(S); rep['row_parts_free_after'] = s.free(S); s.close()
    rep['row_class'] = target_class(rep['row_after']) if rep['row_after'] else None
    eq = sorted(''.join(str(dict(zip((a, b, c, d), w))[v]) for v in S) for w in [(0, 0, 0, 0), (0, 0, 1, 1), (1, 1, 0, 0), (1, 1, 1, 1)])
    rep['row_is_a_eq_b_and_c_eq_d'] = rep['row_after'] == eq
    rep['tied_pair_held'] = any(c in k and d in k for k in P)
    t0 = time.time()
    rep['faithful_P_plus_write'] = growth.faithful(P + [write]) if faithful_checks else None
    rep['t_faithful_s'] = round(time.time() - t0, 1)
    if rep['row_class'] != (0, 2):
        car = {(al, v): (None, []) for al in (0, 1) for v in (0, 1)}
    else:
        car = carriers(P, a, b, c, d, t)
    rep['carriers'] = {f'{al}{v}': [list(x) for x in lst] for (al, v), (prem, lst) in car.items()}
    rep['premise_t_forced'] = {f'{al}{v}': prem for (al, v), (prem, lst) in car.items()}
    union0 = sorted({x for v in (0, 1) for x in car[(0, v)][1]})
    both0 = sorted(set(car[(0, 0)][1]) & set(car[(0, 1)][1]))
    rep['partA'] = 'both values' if both0 else ('one value' if union0 else 'none')
    # Q readings for each carrier
    Qinfo = {}
    sw = Sat(P + [write])
    for (x, y) in union0:
        Q = sorted((a, b, x, y))
        qm = sw.missing(Q); qf = sw.free(Q)
        rel_P = six_name(P, a, b, c, d, x, y)
        rel_Pminus = six_name([k for k in P if k != tuple(sorted((x, y, t)))], a, b, c, d, x, y)
        Qinfo[(x, y)] = {'Q': Q, 'missing': qm, 'free': qf, 'one_pair': len(qm) == 2 and qf,
                         'Q_before_write': miss(P, Q),
                         'six_name_on_P': all(v[1] for v in rel_P.values()),
                         'six_name_on_P_minus_carrier': all(v[1] for v in rel_Pminus.values()),
                         'premises_satisfiable': all(v[0] for v in rel_P.values()),
                         'carrier_in_lower': tuple(sorted((x, y, t))) in set(base),
                         'carrier_index': P.index(tuple(sorted((x, y, t))))}
    sw.close()
    rep['Q'] = {f'{x},{y}': v for (x, y), v in Qinfo.items()}
    # plants
    Pw = P + [write]
    n = 1 + max(max(k) for k in Pw)
    h, k_ = n, n + 1
    T = sorted((a, b, h, k_))
    plants = []
    for cc, dd in ((c, d), (d, c)):
        us = sorted({u for kk in Pw if cc in kk for u in kk if u != cc})
        for u in us:
            w1, w2, w3 = tuple(sorted((cc, u, h))), tuple(sorted((cc, h, k_))), tuple(sorted((dd, h, k_)))
            pr = {'through': cc, 'third': dd, 'u': u}
            bf1 = my_bad_fan(Pw + [w1], w1); abf1 = archived_bad_fan(Pw, w1)
            pr['w1'] = not bf1; pr['w1_agree'] = bf1 == abf1
            if bf1:
                plants.append(pr); continue
            bf2 = my_bad_fan(Pw + [w1, w2], w2); abf2 = archived_bad_fan(Pw + [w1], w2)
            pr['w2'] = not bf2; pr['w2_agree'] = bf2 == abf2
            if bf2:
                plants.append(pr); continue
            pr['target_before_closing'] = 16 - len(miss(Pw + [w1, w2], T))
            bf3 = my_bad_fan(Pw + [w1, w2, w3], w3); abf3 = archived_bad_fan(Pw + [w1, w2], w3)
            pr['w3_badfan'] = bf3; pr['w3_agree'] = bf3 == abf3
            if bf3:
                pr['legal'] = False; plants.append(pr); continue
            pr['legal'] = True
            F = Pw + [w1, w2, w3]
            s3 = Sat(F); tm = s3.missing(T); pr['target_missing'] = tm; pr['target_free'] = s3.free(T); s3.close()
            pr['target_class'] = target_class(tm) if tm else None
            plants.append(pr)
    rep['n_plants'] = len(plants)
    legal = [p for p in plants if p.get('legal')]
    rep['n_legal'] = len(legal)
    rep['gate_agree'] = all(p.get(k, True) for p in plants for k in ('w1_agree', 'w2_agree', 'w3_agree'))
    rep['all_before_closing_16'] = all(p['target_before_closing'] == 16 for p in plants if 'target_before_closing' in p)
    rep['legal_targets'] = sorted({(tuple(p['target_missing']), p['target_free']) for p in legal})
    # archived whole-stage gate on closings: on the first `faithful_checks` legal copies
    fa = []
    for p in legal[:faithful_checks]:
        w1, w2, w3 = tuple(sorted((p['through'], p['u'], h))), tuple(sorted((p['through'], h, k_))), tuple(sorted((p['third'], h, k_)))
        t0 = time.time(); fa.append(growth.faithful(Pw + [w1, w2, w3])); rep['t_faithful_final_s'] = round(time.time() - t0, 1)
    rep['archived_faithful_on_closings'] = fa
    # the tests on each legal copy (or only the first)
    tests = []
    for p in (legal if all_copies else legal[:1]):
        if not (p['target_class'] == (0, 2) and p['target_free']):
            continue
        cc, dd, u = p['through'], p['third'], p['u']
        w1, w2, w3 = tuple(sorted((cc, u, h))), tuple(sorted((cc, h, k_))), tuple(sorted((dd, h, k_)))
        F = Pw + [w1, w2, w3]
        target = p['target_missing']
        r = {'through': cc, 'u': u}
        noW = P + [w1, w2, w3]
        r['first_delete_write_restores_all'] = miss(noW, T) == []
        r['first_reimpose_row_removes'] = miss(noW, T, forbid_clauses(S, rep['row_after'])) == target
        alleq = [w for w in rep['row_after'] if w in ('0000', '1111')]
        r['half'] = miss(noW, T, forbid_clauses(S, alleq))
        sec = {}
        for (x, y), qi in Qinfo.items():
            if not qi['one_pair']:
                sec[f'{x},{y}'] = None; continue
            carrier = tuple(sorted((x, y, t)))
            G1 = [kk for kk in F if kk != write]
            G2 = [kk for kk in F if kk != carrier]
            G12 = [kk for kk in F if kk not in (write, carrier)]
            G3 = [kk for kk in F if kk != w3]
            q = {'del_write': miss(G1, T) == [], 'del_carrier': miss(G2, T) == [],
                 'reimpose_Q_both_deleted': miss(G12, T, forbid_clauses(qi['Q'], qi['missing'])) == target,
                 'del_closing': miss(G3, T) == []}
            # B394's own wording: reimpose Q in each cut separately
            q['reimpose_Q_cut_write'] = miss(G1, T, forbid_clauses(qi['Q'], qi['missing'])) == target
            q['reimpose_Q_cut_carrier'] = miss(G2, T, forbid_clauses(qi['Q'], qi['missing'])) == target
            q['pass4'] = q['del_write'] and q['del_carrier'] and q['reimpose_Q_both_deleted'] and q['del_closing']
            sec[f'{x},{y}'] = q
        r['second'] = sec
        r['b394'] = any(q and q['pass4'] for q in sec.values())
        tests.append(r)
    rep['tests'] = tests
    rep['b394_copies'] = sum(r['b394'] for r in tests)
    rep['b394_any'] = any(r['b394'] for r in tests)
    return rep, plants


def compare(rep, plants, name, row):
    """Compare with the study's own out file for this row."""
    o = json.loads((ROOT / 'research/COPY-UP-20261208-001/out' / (name + '.json')).read_text())
    rs = [r for r in o['results'] if r['set'] == row['set'] and r['birth'] == row['birth']]
    assert len(rs) == 1
    r = rs[0]
    theirs = {(p['copy_through'], p['u']): p for p in r['plants']}
    mine = {(p['through'], p['u']): p for p in plants}
    diff = []
    if set(theirs) != set(mine):
        diff.append(['plant keys differ', sorted(set(theirs) ^ set(mine))])
    for key in set(theirs) & set(mine):
        tp, mp = theirs[key], mine[key]
        if bool(tp.get('legal')) != bool(mp.get('legal')):
            diff.append([key, 'legal', tp.get('legal'), mp.get('legal')])
        if tp.get('legal') and mp.get('legal'):
            if tp['target_missing'] != mp['target_missing'] or tp['target_parts_free'] != mp['target_free']:
                diff.append([key, 'target', tp['target_missing'], mp['target_missing']])
        if tp['write1'][0] != mp['w1']:
            diff.append([key, 'w1', tp['write1'], mp['w1']])
        if 'target_words_before_closing' in tp and tp['target_words_before_closing'] != mp.get('target_before_closing'):
            diff.append([key, 'before closing'])
    # tests
    mt = {(x['through'], x['u']): x for x in rep['tests']}
    for key, tp in theirs.items():
        if 'tests' in tp and key in mt:
            tt, mm = tp['tests'], mt[key]
            if tt['b394_end_to_end'] != mm['b394']:
                diff.append([key, 'b394', tt['b394_end_to_end'], mm['b394']])
            if tt['first_delete_write_restores_all'] != mm['first_delete_write_restores_all'] or tt['first_reimpose_row_removes_them'] != mm['first_reimpose_row_removes']:
                diff.append([key, 'first test'])
            if sorted(tt['half_reimpose_removes']) != mm['half']:
                diff.append([key, 'half'])
            for q in tt['second']:
                x, y = [v for v in q['Q'] if v not in row['pair']]
                mq = mm['second'].get(f'{x},{y}', 'absent')
                if mq == 'absent':
                    diff.append([key, 'Q absent in mine', q['Q']]); continue
                if (mq is None) != (not q['one_pair_implied_knot']):
                    diff.append([key, 'Q one-pair', q['Q']]); continue
                if mq is not None:
                    for a_, b_ in (('delete_write_restores_all', 'del_write'), ('delete_carrier_restores_all', 'del_carrier'),
                                   ('reimpose_Q_alone_removes', 'reimpose_Q_both_deleted'), ('delete_closing_restores', 'del_closing')):
                        if q[a_] != mq[b_]:
                            diff.append([key, q['Q'], a_, q[a_], mq[b_]])
    pa = r.get('part_a')
    if pa and pa['one_knot_carries'] != rep['partA']:
        diff.append(['partA', pa['one_knot_carries'], rep['partA']])
    if pa:
        mine0 = sorted(map(tuple, rep['carriers']['00'])); mine1 = sorted(map(tuple, rep['carriers']['01']))
        if sorted(map(tuple, pa['carriers_0'])) != mine0 or sorted(map(tuple, pa['carriers_1'])) != mine1:
            diff.append(['partA carriers', pa, rep['carriers']])
    return diff


def held_closing_faithful(base, upper, row, plants):
    """For a held row: run the archived whole-stage reader on the first plant that reached the closing."""
    i = row['birth']; write = tuple(sorted(row['write']))
    Pw = base + upper[:i] + [write]
    n = 1 + max(max(k) for k in Pw); h, k_ = n, n + 1
    for p in plants:
        if 'w3_badfan' in p:
            w1, w2, w3 = tuple(sorted((p['through'], p['u'], h))), tuple(sorted((p['through'], h, k_))), tuple(sorted((p['third'], h, k_)))
            return growth.faithful(Pw + [w1, w2, w3])
    return None


def main():
    mode = sys.argv[1]
    if mode == 'stage':
        # every 0 -> 2 row of one stage, all kinds; full plants; tests on every legal (0,2) copy; compare with the study
        name = sys.argv[2]
        base, upper = load(name)
        out = []
        t00 = time.time()
        for row in rows_of(name):
            if not (row['pairs_before'] == 0 and row['pairs_after'] == 2):
                continue
            t0 = time.time()
            rep, plants = recheck_row(name, base, upper, row, all_copies=True, faithful_checks=1)
            rep['kind'] = 'one-one' if rep['row_class'] == (1, 1) else ('held' if rep['tied_pair_held'] else 'unheld')
            rep['diff_vs_study'] = compare(rep, plants, name, row)
            rep['b394_outcomes_over_copies'] = sorted({r['b394'] for r in rep['tests']})
            rep['refused_closings'] = sum(1 for p in plants if p.get('w3_badfan'))
            rep['reached_closing'] = sum(1 for p in plants if 'w3_badfan' in p)
            rep['w1_refused'] = sum(1 for p in plants if not p['w1'])
            rep['legal_target_sets'] = sorted({tuple(p['target_missing']) for p in plants if p.get('legal')})
            if rep['kind'] == 'held' and len(out) < 10**9 and not any(o['kind'] == 'held' and o.get('held_closing_faithful') is not None for o in out):
                rep['held_closing_faithful'] = held_closing_faithful(base, upper, row, plants)
            rep['seconds'] = round(time.time() - t0, 2)
            out.append(rep)
        (HERE / 'stages').mkdir(exist_ok=True)
        (HERE / 'stages' / f'{name}.json').write_text(json.dumps(out, default=str) + '\n')
        from collections import Counter
        C = Counter()
        for r in out:
            C[r['kind']] += 1
            C[r['kind'] + ' legal'] += r['n_legal'] > 0
            C[r['kind'] + ' b394 rows'] += r['b394_any']
            C['diff rows'] += bool(r['diff_vs_study'])
            if r['kind'] != 'one-one':
                C['partA ' + r['partA']] += 1
        print(name, dict(C), round(time.time() - t00, 1), 's', flush=True)
    if mode == 'rows':
        # rows NAME:SETCSV ... full end-to-end on each, all copies
        out = []
        cache = {}
        for spec in sys.argv[2:]:
            name, sset = spec.split(':')
            sset = [int(v) for v in sset.split(',')]
            if name not in cache:
                cache[name] = load(name)
            base, upper = cache[name]
            row = [r for r in rows_of(name) if r['set'] == sset and r['pairs_before'] == 0 and r['pairs_after'] == 2]
            assert len(row) == 1, (name, sset, len(row))
            row = row[0]
            t0 = time.time()
            rep, plants = recheck_row(name, base, upper, row, all_copies=True, faithful_checks=2)
            rep['diff_vs_study'] = compare(rep, plants, name, row)
            rep['seconds'] = round(time.time() - t0, 1)
            print(json.dumps({k: v for k, v in rep.items() if k not in ('tests',)}, default=str)[:3000], flush=True)
            out.append(rep)
        tag = sys.argv[2].split(':')[0] + '_' + str(len(out))
        (HERE / f'rows_{tag}.json').write_text(json.dumps(out, default=str) + '\n')


if __name__ == '__main__':
    main()
