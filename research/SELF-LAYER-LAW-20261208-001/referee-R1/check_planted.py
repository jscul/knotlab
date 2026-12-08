"""Claim 4: the planted depth-three control, rebuilt with my own code.

Pattern: from artifacts/FIFTH-JOIN-TAIL-20261206-001C/.../depth3.json and module.json I rebuild the lower in the rooted
order (module 0 in `rooted_source_order` mapped by its `original_map`, then the separator rows, then module 1 the same
way) and the 22 upper births, and check it equals the archived lower (110 knots) as a set.
Attachability of the pattern by itself: (i) every prefix faithful (my SAT-cover check, pattern names only), (ii) no
pair of names other than y=4, z=33 with both N(i,j,4) and N(i,j,33), (iii) each write pays a pair held at its turn
(in the pattern or the entrance pair) with at most one new name, and an old third is reached from a name of a held
pair by a partner route through pattern names.
Planting: on a stored walk-law exterior (the study's seed-1 history at b = 9/10 cut at 300 births, plus two exteriors
of my choice), launch y fresh on a held pair (a, c) and z fresh on (a, y), then plant every pattern write; check each
write with my faithfulness check on the whole stage, the held pair and the route through D on the whole stage, and
the exterior's incidence at (y, z). The archived gate (growth.Held + bad_fan + ModelBank.check) is also run as a black
box on each write and on a few refused offers, to compare with my check at this size.
Run from the repository root (four threads):
  prlimit --as=8589934592 -- .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/referee-R1/check_planted.py
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import gzip
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
ART = ROOT / 'artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules'
sys.path.insert(0, str(HERE))
import rlib  # noqa: E402


def build_pattern(depth_file='depth3.json'):
    d = json.loads((ART / depth_file).read_text())
    base = [tuple(k) for k in json.loads((ART / 'module.json').read_text())['source_module']['base']]
    order = d['rooted_source_order']
    assert sorted(order) == list(range(len(base)))
    lower_set = {tuple(sorted(k)) for k in d['lower']}
    seq = []
    for i, mod in enumerate(d['modules']):
        if i:
            seq += [tuple(sorted(d['lower'][j])) for j in d['separators'][i - 1]['rows']]
        mp = mod['original_map']
        seq += [tuple(sorted(mp[v] for v in base[j])) for j in order]
    upper = [tuple(sorted((*p, z))) for p, z, _ in d['upper']]
    upper_fresh = [bool(f) for _, _, f in d['upper']]
    return d, seq, upper, upper_fresh, lower_set


def pattern_checks(seq, upper, y=4, z=33, faith=None, check_faith=True):
    """(i), (ii), (iii) on the pattern by itself."""
    H = seq + upper
    out = {'writes': len(H), 'lower': len(seq), 'upper': len(upper)}
    # (ii)
    with_y = {tuple(sorted(set(k) - {y})) for k in H if y in k}
    with_z = {tuple(sorted(set(k) - {z})) for k in H if z in k}
    out['ii_bad_pairs'] = [p for p in with_y & with_z if y not in p and z not in p]
    # (iii)
    names = {y, z}
    held = {(min(y, z), max(y, z))}
    nb = {}
    bad, routes, fresh_count = [], [], 0
    knots = []
    for idx, k in enumerate(H):
        new = [v for v in k if v not in names]
        hp = [p for p in combinations(k, 2) if p in held]
        rec = None
        if len(new) > 1 or not hp:
            bad.append((idx, k, 'pair or new names'))
        if not new:
            rs = [rlib.route(nb, p, next(v for v in k if v not in p), names) for p in hp]
            rs = [r for r in rs if r]
            if not rs:
                bad.append((idx, k, 'no route'))
            else:
                routes.append(min(len(r) - 1 for r in rs))
        else:
            fresh_count += 1
        knots.append(k)
        names.update(k)
        held.update(combinations(k, 2))
        for a in k:
            nb.setdefault(a, set()).update(v for v in k if v != a)
    out['iii_failures'] = bad
    out['fresh_writes'] = fresh_count
    out['old_writes'] = len(H) - fresh_count
    out['old_route_lengths'] = dict(sorted(Counter(routes).items()))
    # (i) every prefix faithful by itself
    if check_faith:
        ren = {v: i for i, v in enumerate(sorted(names))}
        nonf, states, calls = [], None, 0
        for i in range(1, len(H) + 1):
            st = [tuple(sorted(ren[v] for v in k)) for k in H[:i]]
            n = max(max(k) for k in st) + 1
            ok, states, c = faith.check(st, n, states=states, want_states=True)
            calls += c
            if not ok:
                nonf.append(i)
                states = None
        out['i_unfaithful_prefixes'] = nonf
        out['i_sat_calls'] = calls
    return out


def archived_gate(stage_knots, t):
    sys.path.insert(0, str(STUDY))
    import grow_walk  # black box
    growth = grow_walk.growth
    stage = growth.Held(list(stage_knots))
    n = stage.n
    stage.add(t)
    if stage.bad_fan([t]):
        return False
    if t[-1] >= n:
        return True
    return bool(growth.ModelBank(304).check(stage.knots, stage.n, Counter())[0])


def plant(exterior, seq, upper, faith, rng, y_local=4, z_local=33, gate_sample=6, launch=None):
    stage = [tuple(sorted(k)) for k in exterior]
    n = max(max(k) for k in stage) + 1
    ok0, states, _ = faith.check(stage, n, want_states=True)
    pairs = rlib.held_pairs(stage)
    while True:  # a held pair on which a fresh name is admitted (my check)
        a, c = launch if launch else rng.choice(pairs)
        if faith.check(stage + [tuple(sorted((a, c, n)))], n + 1, states=states)[0]:
            break
    y = n
    stage.append(tuple(sorted((a, c, y))))
    z = n + 1
    stage.append(tuple(sorted((a, y, z))))
    n += 2
    okl, states, _ = faith.check(stage, n, states=states, want_states=True)
    # exterior incidence at (y, z)
    wy = {tuple(sorted(set(k) - {y})) for k in stage if y in k}
    wz = {tuple(sorted(set(k) - {z})) for k in stage if z in k}
    incidence = [p for p in wy & wz if y not in p and z not in p]
    names = {y_local: y, z_local: z}
    D = {y, z}
    log, fails, gate_dis = [], [], []
    refused_checked = 0
    for phase, writes in (('lower', seq), ('upper', upper)):
        for k in writes:
            loc_new = [v for v in k if v not in names]
            for v in loc_new:
                names[v] = n
                n += 1
            t = tuple(sorted(names[v] for v in k))
            held = set(p for kk in stage for p in combinations(kk, 2))
            hp = [p for p in combinations(t, 2) if p in held]
            nb = rlib.partners(stage)
            rec = {'phase': phase, 'knot': t, 'fresh': bool(loc_new), 'held_pairs': len(hp)}
            if not loc_new:
                rs = [rlib.route(nb, p, next(v for v in t if v not in p), D) for p in hp]
                rs = [r for r in rs if r]
                rec['route'] = min(len(r) - 1 for r in rs) if rs else None
            ok, states, _ = faith.check(stage + [t], n, states=states, want_states=True)
            rec['faithful'] = ok
            arch = archived_gate(stage, t)
            rec['archived'] = arch
            if arch != ok:
                gate_dis.append(rec)
            good = ok and hp and len(loc_new) <= 1 and (loc_new or rec['route'])
            if not good:
                fails.append(rec)
            stage.append(t)
            D.update(t)
            log.append(rec)
            # a few random old offers on the current stage, both checks (discrimination at this size)
            if rng.random() < 0.05 and refused_checked < gate_sample:
                hpairs = rlib.held_pairs(stage)
                for _ in range(5):
                    p = rng.choice(hpairs)
                    zz = rng.randrange(n)
                    off = tuple(sorted((*p, zz)))
                    if zz in p or off in stage:
                        continue
                    mine = faith.check(stage + [off], n, states=states)[0]
                    arch2 = archived_gate(stage, off)
                    refused_checked += 1
                    if mine != arch2:
                        gate_dis.append({'offer': off, 'mine': mine, 'archived': arch2})
                    if not mine:
                        break
    return {'exterior_knots': len(exterior), 'launch': {'a': a, 'c': c, 'y': y, 'z': z}, 'exterior_faithful': ok0,
            'launch_faithful': okl, 'exterior_incidence_pairs': incidence, 'writes': len(log),
            'admitted_all': all(r['faithful'] for r in log), 'failures': fails,
            'old_writes': sum(not r['fresh'] for r in log),
            'longest_route': max(r['route'] for r in log if not r['fresh']),
            'route_lengths': dict(sorted(Counter(r['route'] for r in log if not r['fresh']).items())),
            'archived_vs_mine_disagreements': gate_dis, 'random_offers_compared': refused_checked,
            'final_names': n}


def load_history(fname, births):
    h = json.loads(gzip.decompress((STUDY / 'histories' / fname).read_bytes()))
    return [tuple(k) for k in h['start']] + [tuple(k) for k in h['accepted'][:births]]


def main():
    t0 = time.time()
    faith = rlib.Faith(seed=11, start_states=200)
    d, seq, upper, upper_fresh, lower_set = build_pattern()
    out = {'rebuild': {'lower_matches_archive': set(seq) == lower_set and len(seq) == len(lower_set) == 110,
                       'first_knot': seq[0], 'upper_births': len(upper), 'upper_fresh': sum(upper_fresh)}}
    out['pattern'] = pattern_checks(seq, upper, faith=faith)
    print('pattern', {k: v for k, v in out['pattern'].items()}, round(time.time() - t0), flush=True)
    # the study's control exterior and two of my choice
    rng = random.Random(20261208)
    out['plants'] = {}
    for label, fname, births, launch in (('study_seed1_c0.9_300', 'W0.5_c0.9_s1_b1600.json.gz', 300, (11, 104)),
                                         ('seed3_c0.5_400', 'W0.5_c0.5_s3_b900.json.gz', 400, None),
                                         ('seed24_c0.9_700', 'W0.5_c0.9_s24_b1600.json.gz', 700, None)):
        ext = load_history(fname, births)
        res = plant(ext, seq, upper, faith, rng, launch=launch)
        out['plants'][label] = res
        print(label, {k: v for k, v in res.items() if k not in ('failures',)}, len(res['failures']),
              round(time.time() - t0), flush=True)
    # compare with the study's planted_control.json
    pc = json.loads((STUDY / 'planted_control.json').read_text())
    out['study_planted_control'] = {k: pc[k] for k in ('exterior_names', 'launch', 'exterior_incidence_pairs',
                                                       'target_writes', 'old_writes', 'longest_route', 'passes')}
    out['seconds'] = round(time.time() - t0, 1)
    (HERE / 'check_planted.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
