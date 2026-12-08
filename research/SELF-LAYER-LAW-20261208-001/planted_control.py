"""Planted control of the proof's mechanics: grow the depth-three target on a walk-law stage, every write through the gate.

Exterior: a stored walk-law history (b = 9/10, s = 1/2, seed 1) cut after 300 births. Launch: a fresh name y on the pair
of the last fresh birth (a, c), then a fresh name z on (a, y). Target: the every-depth construction at depth three
(FIFTH-JOIN-TAIL, `depth3.json`: two 47-name constituents sharing original 4, one separator, 22 upper births), its lower
in the rooted order of ALMOST-SURE-JOIN-SUPPLY (each constituent from its entry pair, local 4 and 33 being y and z), then
its upper births. Every write must be admitted by the archived gate on the whole stage (bad fan, then the exact word scan
for an old third), must pay a held pair, and for an old third must be reached from a name of its pair by a route of
partners whose names before the third are target names (Lemma 2's hypothesis). The exterior's incidence condition at
(y, z) is checked at the launch. Run from the repository root:
  .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/planted_control.py
"""
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import grow_walk  # noqa: E402  (patches growth.Held with the partner map)
growth = grow_walk.growth
ART = ROOT / 'artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules'


def admitted(stage, bank, t):
    """The archived gate on one offer (growth.generate, cadence one): bad fan, then fresh or the exact word scan."""
    n = stage.n
    stage.add(t)
    if stage.bad_fan([t]):
        stage.undo(n)
        return False, 'bad_fan'
    if t[-1] >= n:
        return True, 'fresh'
    ok, _ = bank.check(stage.knots, stage.n, Counter())
    if not ok:
        stage.undo(n)
        return False, 'word_scan'
    return True, 'word_scan'


def route(stage, pair, third, inside):
    """Shortest route of partners from a name of the pair to the third whose names before the third are inside."""
    prev = {v: None for v in pair if v in inside}
    frontier = deque(prev)
    while frontier:
        v = frontier.popleft()
        for w in sorted(stage.nb.get(v, ())):
            if w == third:
                path = [w, v]
                while prev[path[-1]] is not None:
                    path.append(prev[path[-1]])
                return path[::-1]
            if w not in prev and w in inside:
                prev[w] = v
                frontier.append(w)
    return None


def target_order():
    d = json.loads((ART / 'depth3.json').read_text())
    base = [tuple(k) for k in json.loads((ART / 'module.json').read_text())['source_module']['base']]
    order, lower = d['rooted_source_order'], {tuple(sorted(k)) for k in d['lower']}
    seq = []
    for i, mod in enumerate(d['modules']):
        if i:
            seq += [tuple(sorted(d['lower'][j])) for j in d['separators'][i - 1]['rows']]
        m = mod['original_map']
        seq += [tuple(sorted(m[v] for v in base[j])) for j in order]
    assert set(seq) == lower and len(seq) == len(lower) == 110
    assert set(seq[0]) == {4, 32, 33}
    upper = [tuple(sorted((*p, z))) for p, z, _ in d['upper']]
    return seq, upper, d


def main():
    h = json.loads(gzip.decompress((HERE / 'histories/W0.5_c0.9_s1_b1600.json.gz').read_bytes()))
    knots = [tuple(k) for k in h['start']] + [tuple(k) for k in h['accepted'][:300]]
    stage = growth.Held(knots)
    bank = growth.ModelBank(304)
    n0 = stage.n
    seen, last_fresh = set(), None
    for k in knots:
        if any(v not in seen for v in k) and seen:
            last_fresh = k
        seen.update(k)
    a, c = sorted(v for v in last_fresh if v != max(last_fresh))
    y = stage.n
    ok_y = admitted(stage, bank, (a, c, y))
    z = stage.n
    ok_z = admitted(stage, bank, tuple(sorted((a, y, z))))
    exterior = list(stage.knots)
    incidence = [(i, j) for i, j in combinations(range(stage.n), 2) if {i, j}.isdisjoint({y, z})
                 and tuple(sorted((i, j, y))) in stage.have and tuple(sorted((i, j, z))) in stage.have]
    seq, upper, d = target_order()
    names = {4: y, 33: z}
    inside = {y, z}
    log, failures = [], []
    for phase, writes in (('lower', seq), ('upper', upper)):
        for k in writes:
            fresh_local = [v for v in k if v not in names]
            assert len(fresh_local) <= 1, k
            for v in fresh_local:
                names[v] = stage.n
            t = tuple(sorted(names[v] for v in k))
            new = [v for v in t if v >= stage.n]
            held = [p for p in combinations(t, 2) if p in stage.fans]
            rec = {'phase': phase, 'local': list(k), 'knot': list(t), 'fresh': bool(new), 'held_pairs': len(held)}
            if not new:
                routes = [route(stage, p, next(v for v in t if v not in p), inside) for p in held]
                routes = [r for r in routes if r]
                rec['route'] = min(routes, key=len) if routes else None
            ok, why = admitted(stage, bank, t)
            rec['admitted'], rec['gate'] = ok, why
            inside.update(t)
            good = ok and held and len(new) <= 1 and (new or rec['route'])
            if not good:
                failures.append(rec)
                if not ok:
                    stage.add(t)          # keep planting to see every failure
            log.append(rec)
    out = {'exterior_births': 300, 'exterior_names': n0, 'launch': {'a': a, 'c': c, 'y': y, 'z': z,
                                                                     'y_admitted': ok_y, 'z_admitted': ok_z},
           'exterior_incidence_pairs': incidence, 'target_writes': len(log),
           'old_writes': sum(not r['fresh'] for r in log),
           'longest_route': max((len(r['route']) - 1 for r in log if r.get('route')), default=0),
           'failures': failures, 'passes': not failures and ok_y[0] and ok_z[0] and not incidence, 'log': log}
    (HERE / 'planted_control.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    print({k: out[k] for k in ('exterior_names', 'launch', 'exterior_incidence_pairs', 'target_writes', 'old_writes',
                               'longest_route', 'passes')}, len(failures), 'failures')


if __name__ == '__main__':
    main()
