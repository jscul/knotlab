"""thin.py: thin rule A's height-3 stage back to strictness.  THIN-TIE-20261203-001.

Rule A (TIE-EVERY, A351): beneath every knot of the 48-knot tied layer S2 the first cover P6, beneath the special
knot(s) the seven-knot T7-form cover.  It leaves spare knots at the top for every placement.  Thinning (written, a
scaffold, A352): repeatedly take the knots not needed at the top, in an order (ORDER = 'name', or a seed: a fresh seeded shuffle after each drop), and drop
the first whose removal keeps every crossing bound (layers 1 and 2) and which the rest does not force (some state of
the rest has its three distinctions equal, so the gate is not made to refuse an implied, unheld knot); recompute; stop
when no knot is spare (strict) or no spare knot can be dropped (stuck).
For SPECIAL = one knot (the 16 rotation classes of S2's knots, one representative each) or 'class' (the three knots
of a rotation class at once).  The end stage is read: strict, the gate, shared-pair pieces, how many knots of the T7-form
cover(s) and of the first covers were dropped, and whether the rest restricts the parts beneath each first-level copy,
each Q part and each height-2 knot (TIE-EVERY's rules.reach).
Usage: thin.py MODE ORDER   (MODE: one | class; ORDER: name | a seed)"""
import sys, json, random, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TIE-EVERY-20261203-001'))
_argv = sys.argv[:]
import tieevery as TE, rules as RU
sys.argv = _argv
H, R, tied = TE.H, TE.R, TE.tied

S2 = R.advisor_stage()
CR = TE.crossings({2: S2})


def rot(x):
    g, r = divmod(x, 9); i, m = divmod(r, 3)
    return g * 9 + 3 * ((i + 1) % 3) + m


def rot_knot(k):
    return tuple(sorted(rot(x) for x in k))


def classes():
    seen = set(); out = []
    for k in S2:
        if k in seen:
            continue
        c = [k, rot_knot(k), rot_knot(rot_knot(k))]
        assert all(x in set(S2) for x in c)
        seen |= set(c); out.append(c)
    return out


def needed(K):
    tw = tied.Tower(K, 3, CR); r = tw.read()
    return tw, r


def forced(tw, i):
    """does the rest (every knot but i) force knot i's triple not all equal?"""
    act = tw.sel[:i] + tw.sel[i + 1:]
    lits = [x + 1 for x in tw.knots[i]]
    return not (tw.s.solve(assumptions=act + [-l for l in lits]) or tw.s.solve(assumptions=act + lits))


def crossings_bound_without(tw, i):
    act = tw.sel[:i] + tw.sel[i + 1:]
    if not tw.bound(tw.top, act):
        return False
    return all(tw.bound(tw.lits(j, t), act) for j, ts in tw.crossings.items() for t in ts)


def thin(K, order, special_cover):
    K = list(K); log = []
    rng = random.Random(order) if order != 'name' else None
    while True:
        tw, r = needed(K)
        need = [not tw.bound(tw.top, tw.sel[:i] + tw.sel[i + 1:]) for i in range(len(K))]
        spare = [i for i in range(len(K)) if not need[i]]
        if not spare:
            return K, log, 'strict'
        cand = sorted(spare, key=lambda i: tw.knots[i]) if rng is None else rng.sample(spare, len(spare))
        dropped = None
        for i in cand:
            if crossings_bound_without(tw, i) and not forced(tw, i):
                dropped = i; break
        if dropped is None:
            return K, log, f'stuck with {len(spare)} spare'
        k = tw.knots[dropped]
        log.append({'dropped': list(k), 'from the seven-knot cover': k in special_cover, 'spare before': len(spare)})
        K = [x for x in K if x != k]


if __name__ == '__main__':
    mode, order = sys.argv[1], sys.argv[2]
    order = order if order == 'name' else int(order)
    t0 = time.time(); rows = []
    Q = [[k for k in S2 if (k[1] - 9) // 3 == i] for i in range(3)]
    copies = [[k for k in S2 if H.blocks(k) == H.COPY_BLOCKS[ci]] for ci in range(H.NT)]
    named = {f'copy {list(H.T[ci])}': copies[ci] for ci in range(H.NT)}
    named.update({f'Q_{i}': Q[i] for i in range(3)})
    named.update({f'knot {list(k)}': [k] for k in S2})
    for cls in classes():
        special = cls[:1] if mode == 'one' else cls
        K3, pm = TE.lay(S2, 2, set(special))
        cover = {k for k, p in pm.items() if p in set(special)}
        Kt, log, end = thin(K3, order, cover)
        row = {'special': [list(s) for s in special], 'end': end, 'knots before': len(K3), 'knots after': len(Kt),
               'dropped from the seven-knot cover(s)': sum(e['from the seven-knot cover'] for e in log),
               'dropped from first covers': sum(not e['from the seven-knot cover'] for e in log), 'drops': log}
        rd = TE.read(Kt, 3, {2: S2}, gate=True, need=(end == 'strict'))
        row.update({k: v for k, v in rd.items() if k in ('strict', 'knots needed', 'crossings bound', 'gate', 'shared-pair components', 'work groups (layer-1 need sets)')})
        if end == 'strict' and rd['gate']:
            pm_t = {k: p for k, p in pm.items() if k in set(Kt)}
            desc = TE.descendants(list(named.values()), [pm_t])
            v = {nm: RU.reach(Kt, D, cap=50000)[0] if D else None for nm, D in zip(named, desc)}
            row['parts never restricted'] = [nm for nm, x in v.items() if x is False]
            row['parts undecided or empty'] = [nm for nm, x in v.items() if x is None]
        rows.append(row)
        print(json.dumps({k: (v if not isinstance(v, list) or len(v) < 8 else f'{len(v)} items') for k, v in row.items() if k != 'drops'}), round(time.time() - t0), flush=True)
    json.dump({'mode': mode, 'order': order, 'rows': rows}, open(HERE / f'out/thin_{mode}_{order}.json', 'w'), indent=1)
