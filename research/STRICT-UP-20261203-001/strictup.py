"""strictup.py: grow height 3 pair by pair beneath layers above of different kinds.  STRICT-UP-20261203-001.

PAIR-GROW's law (`pairgrow.py`): units of crossings sharing two distinctions, births on any knot of the unit's pool
under the registered gate on the whole stage, the check at k = 0 (CHECK = k0) or none (the control), a stuck unit grown
again up to 20 attempts, then thinned.  The layer above (SOURCE):
- 'plain:T' for T in P6, S6, F5, C7: T's plain layer T² (T beneath every knot of T), with T itself as layer 1;
- 'least27', 'held48': CHECK-ABOVE's supplied samples (the 27-knot least layer, HELD-TIE's 48-knot stage), over P6;
- 'grown:FILE:RUN': a thinned height-2 layer grown by PAIR-GROW, over P6;
- 'plainplus:P6': P6² with one knot added that holds a group-0 distinction of one unit and a group-1 distinction of
  another (sharing no pair with any knot), so that exactly those two units stop being private (the causal test).
Every finished, thinned layer is read for both kinds of tower: each knot needed at the top or not; needed for some
crossing of layer 2 or not; kept only because dropping it fails the gate.
Usage: strictup.py SOURCE CHECK LAYERS SEED"""
import sys, json, random, time, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
PGD = ROOT / 'research/PAIR-GROW-20261203-001'; CA = ROOT / 'research/CHECK-ABOVE-20261203-001'
sys.path.insert(0, str(PGD))
_argv = sys.argv[:]
import pairgrow as PG
import tied
sys.argv = _argv
A, G, H3 = PG.A, PG.G, PG.H3


def layers_for(source):
    if source.startswith('plain:'):
        T = [tuple(k) for k in tied.PATTERNS[source.split(':')[1]]]
        return {1: T, 2: [tuple(sorted(k)) for k in tied.plain_crossings(T, 3)[2]]}
    P6 = [tuple(k) for k in A.P6]
    if source == 'plainplus:P6':                      # P6² with one knot that takes a group-0 distinction of one unit
        T = [tuple(k) for k in A.P6]                   # and a group-1 distinction of another: those two units stop
        U = [tuple(sorted(k)) for k in tied.plain_crossings(T, 3)[2]]   # being private
        units = PG.components(U)
        x = units[0][0][0]; y = units[1][0][1]
        held = {(a, b) for k in U for a, b in ((k[0], k[1]), (k[0], k[2]), (k[1], k[2]))}
        z = next(z for z in range(18, 27) if (x, z) not in held and (y, z) not in held)
        return {1: T, 2: sorted(U + [(x, y, z)])}
    if source in ('least27', 'held48'):
        rows = json.load(open(CA / 'out' / 'k2_supplied.json'))['rows']
        r = rows[2] if source == 'least27' else rows[1]
        return {1: P6, 2: [tuple(k) for k in r['thinned list']]}
    _, f, run = source.split(':')
    r = [x for x in json.load(open(f))['rows'] if x['run'] == int(run)][0]
    return {1: P6, 2: [tuple(k) for k in r['thinned list']]}


def kinds(L, K, layers):
    """per knot: needed at the top, needed for some crossing of layer 2, deletion fails the gate"""
    tw = tied.Tower(K, 3, PG.crossings_of(3, layers)); sel = tw.sel
    U = layers[2]; out = collections.Counter()
    for i in range(len(K)):
        act = sel[:i] + sel[i + 1:]
        top = not tw.bound(tw.top, act)
        cross = not all(tw.bound(tw.lits(2, u), act) for u in U)
        gate_kept = not G.gate_fast(K[:i] + K[i + 1:])
        out[('needed at the top' if top else 'spare at the top') + (', needed for a crossing' if cross else '') +
            (', dropping it fails the gate' if gate_kept else '')] += 1
    return dict(out)


if __name__ == '__main__':
    source, check, nlayers, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    layers = layers_for(source); U = layers[2]; t0 = time.time()
    S = H3.states(27, U)
    units = PG.components(U); pools = [PG.unit_pool(u, 3, 'pair') for u in units]
    print('source', source, 'layer above', len(U), 'units', [len(u) for u in units], 'states', len(S),
          round(time.time() - t0, 1), flush=True)
    rng = random.Random(seed); nrng = np.random.default_rng(seed); rows = []
    for i in range(nlayers):
        L = PG.Layer(3, U, units, pools, check, S)
        K, log, ok, secs = PG.grow_layer(L, rng, nrng, 's', 20)
        row = {'run': i, 'finished': ok, 'units': log, 'seconds': secs, 'grown': PG.read(L, K, layers, S),
               'knots list': K}
        if ok:
            T = PG.thin(L, K, rng, U); row['thinned'] = PG.read(L, T, layers, S); row['thinned list'] = T
            row['kinds'] = kinds(L, T, layers)
        rows.append(row)
        print(i, 'finished' if ok else 'failed', len(K), [u['attempts'] for u in log],
              row.get('thinned', {}).get('knots'), row.get('thinned', {}).get('knots needed at the top'),
              row.get('thinned', {}).get('strict'), row.get('kinds'), secs, flush=True)
    tag = f"h3_{source.replace(':', '_').replace('/', '_').replace('.json', '')}_{check}_{seed}"
    (HERE / 'out' / f'{tag}.json').write_text(json.dumps({'argv': sys.argv[1:], 'layers': {str(j): v for j, v in layers.items()},
                                                          'units': units, 'rows': rows}, indent=1))
    print('wrote', tag, round(time.time() - t0, 1))
