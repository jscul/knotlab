"""grow.py: forward growth checked one layer up.  CHECK-ABOVE-20261203-001.

Height 2 beneath P6 (`above.Above`).  From a founder, each step proposes a birth and keeps it only when
- the registered gate reads the new stage faithfully (`tied.faithful`, the gate at the stage's own layer; GATE = 'gate'),
  or not at all (GATE = 'none', the control that keeps only the check from above), or the registered gate with a
  look-ahead (GATE = 'look': also refused when the new stage is dead from above by `above.certificate`, that is, when
  no set of further knots could make the layer finish), or the registered gate with no check from above (GATE =
  'gateonly', the control: the stop is then every crossing bound, read 'bound', and the states lost are counted), or
  the registered gate with the check read with bounded lifts (GATE = 'k0', 'k1', 'k2', 'k3': a state of P6 counts as
  realised only by a lower state with at most k blocks not constant, `above.Bounded`; k0 refuses exactly the knots off
  the crossings' blocks, the check itself is k9), and
- every one of the 126 states P6 allows is still realised below (the check from above).
Births (BIRTH): 'pair', a pool knot sharing a pair of distinctions with a knot held (the recorded 'free' rule, A342's
rival); 'one', sharing one distinction (A342); 'any', any pool knot.  Pool (POOL): 'all', the 729 triples with one
distinction in each group; 'held', HELD-TIE's 648 (no triple (a_i, b_i, c_(i+2))).  Weighting (Q): 'u', uniform over the
births not yet refused at this stage (so a run draws uniformly among the legal births); a number q, a knot off the
crossings' blocks with chance q, else one on a crossing's blocks, each uniform among those not yet refused.  Cadence
(CAD): 1, the gate and the check read after every birth; 2, after every two births, both kept or both refused.
Founder (FOUNDER): 'f', (0, 9, 18); 'r', a pool knot drawn per run; 'c', a knot on a crossing's blocks drawn per run.
Stop: **finished** (every crossing bound; every state of P6 realised, which the check keeps), **stuck** (with CAD = 1,
every eligible birth refused at this stage; with CAD = 2, STALL refused pairs in a row), or CAP births.
A finished stage is then **thinned**: in a seeded order (THIN = 'r') or newest first (THIN = 'n'), drop a knot whenever
the rest still binds every crossing and passes the gate (or GATE = 'none': still binds), until no knot can be dropped;
dropping a knot never loses a realised state, so the thinned stage is finished too.  Every result is read (`read`).
Usage: grow.py BIRTH POOL GATE CAD Q FOUNDER THIN RUNS SEED [CAP]"""
import sys, itertools, json, random, time, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/HELD-TIE-20261203-001'))
_argv = sys.argv[:]
import above as A
import heldtie as H
import tied, apart
import takeup as tk
sys.argv = _argv

FOUNDER = (0, 9, 18)
ALL = sorted(set(itertools.product(range(9), range(9, 18), range(18, 27))))
HELD_POOL = sorted(H.pool('cover+join'))


def gate_fast(K):
    """the registered gate read by TAKE-UP's exact reader (`takeup.Reader`, sampled states, every unseen word decided by
    SAT); every accepted stage and a sample of the refused ones are read again by the registered gate (`tied.faithful`)"""
    held = sorted({x for k in K for x in k}); nm = {x: i for i, x in enumerate(held)}
    return bool(tk.Reader(len(held), [tuple(sorted(nm[x] for x in k)) for k in K]).read()['faithful'])


def pool(kind):
    return ALL if kind == 'all' else HELD_POOL


def shares(t, u, k):
    return len(set(t) & set(u)) >= k


def eligible(birth, cand, K, held, extra=()):
    if birth == 'any':
        return [t for t in cand if t not in held and t not in extra]
    k = 2 if birth == 'pair' else 1
    dist = {x for u in list(K) + list(extra) for x in u} if k == 1 else None
    out = []
    for t in cand:
        if t in held or t in extra:
            continue
        if k == 1:
            if any(x in dist for x in t):
                out.append(t)
        elif any(shares(t, u, 2) for u in list(K) + list(extra)):
            out.append(t)
    return out


def cover_class(K, cb):
    """the knots on one crossing's blocks, up to exchanging members inside each of its three blocks (a canonical key)"""
    S = [tuple(x % 3 for x in sorted(t)) for t in K if A.blocks_of(t) == cb]
    best = None
    for p in itertools.product(itertools.permutations(range(3)), repeat=3):
        key = tuple(sorted(tuple(p[g][s[g]] for g in range(3)) for s in S))
        if best is None or key < best:
            best = key
    return best


def read(ab, K, gate=True):
    tw = tied.Tower(K, 2, {1: A.P6}); r = tw.read()
    out = {'knots': len(K), 'strict': r['strict'], 'top bound': r['top bound'],
           'knots needed at the top': r['knots needed at the top'], 'crossings bound': r['crossings'][1]['bound'],
           'states of P6 not realised': len(A.Above(A.P6, 2, K).missing(K)),
           'gate': tied.faithful(K, 27), 'off the crossings': sum(not ab.on_crossing(t) for t in K),
           'joining knots': sum(H.joins(t) for t in K), 'shared-pair components': H.components(K)}
    # needed for the layer: dropping the knot unbinds some crossing (a lower state reads outside P6's states)
    sel = tw.sel; lay = 0
    bound = [u for u in A.P6 if tw.bound(tw.lits(1, u), sel)]
    for i in range(len(K)):
        act = sel[:i] + sel[i + 1:]
        if not all(tw.bound(tw.lits(1, u), act) for u in bound):
            lay += 1
    out['knots needed for the layer'] = lay
    out['cover classes'] = [str(cover_class(K, tuple(sorted(u)))) for u in A.P6]
    out['knots on each crossing'] = [sum(A.blocks_of(t) == tuple(sorted(u)) for t in K) for u in A.P6]
    return out


def thin(ab, K, rng, order, gate):
    K = list(K)
    while True:
        seq = list(range(len(K)))
        if order == 'r':
            rng.shuffle(seq)
        else:
            seq = seq[::-1]
        dropped = False
        for i in seq:
            R = K[:i] + K[i + 1:]
            if ab.bound(R) == len(A.P6) and (not gate or gate_fast(R)):
                K = R; dropped = True; break
        if not dropped:
            return K


def grow(birth, poolk, gate, cad, q, founder, thin_order, runs, seed, cap=400, stall=200, look=False, check=True,
         k=None):
    cand = pool(poolk); rng = random.Random(seed); rows = []
    for run in range(runs):
        ab = A.Above(A.P6, 2, ALL) if k is None else A.Bounded(A.P6, 2, ALL, k)
        if founder == 'f':
            f = FOUNDER
        elif founder == 'c':                            # drawn among the knots on a crossing's blocks
            f = rng.choice([t for t in cand if ab.on_crossing(t)])
        else:
            f = rng.choice(cand)
        K = [f]; held = {f}; t0 = time.time()
        ab.missing(K)                                   # read the founder (the bounded check starts from every lift)
        refused = collections.Counter(); first_above = None; top_first = None; why = None; streak = 0
        tried = set(); checks = collections.Counter()
        while True:
            if ab.bound(K) == len(A.P6):
                why = 'finished' if check else 'bound'; break
            if len(K) >= cap:
                why = 'cap'; break
            if top_first is None and ab.top_bound(K):
                top_first = len(K)
            batch = []
            for _b in range(cad):
                opts = [t for t in eligible(birth, cand, K, held, batch) if (cad > 1 or t not in tried)]
                if not opts:
                    break
                if q != 'u':
                    off = [t for t in opts if not ab.on_crossing(t)]; on = [t for t in opts if ab.on_crossing(t)]
                    opts = off if (off and (not on or rng.random() < float(q))) else on
                batch.append(rng.choice(opts))
            if len(batch) < cad:
                why = 'stuck' if cad == 1 else 'no candidate'; break
            # the check from above first; the gate only if it passes (the bounded check strikes lifts only once kept)
            u = (ab.admits(K, batch, commit=False) if k is not None else ab.admits(K, batch)) if check else True
            g = u and ((not gate) or gate_fast(K + batch))
            ahead = look and u and g and A.certificate(K + batch, ALL)[0]
            if gate and u and (g or rng.random() < 0.05):
                checks['gate verdicts read again'] += 1
                if tied.faithful(K + batch, 27) != g:
                    checks['disagreements'] += 1
            if g and u and not ahead:
                if k is not None:
                    ab.admits(K, batch)
                K = K + batch; held |= set(batch); tried = set(); streak = 0
            else:
                refused['dead ahead' if ahead else ('above' if not u else 'gate')] += 1
                if not u and first_above is None:
                    first_above = len(K)
                if cad == 1:
                    tried.add(batch[0])
                else:
                    streak += 1
                    if streak >= stall:
                        why = 'stuck'; break
        row = {'run': run, 'founder': f, 'stop': why, 'births': len(K) - 1, 'refused': dict(refused),
               'first refusal from above at size': first_above, 'top first bound at size': top_first,
               'gate checks': dict(checks), 'seconds': round(time.time() - t0, 1)}
        row['grown'] = read(ab, K, gate); row['knots list'] = K
        if why in ('finished', 'bound'):
            T = thin(ab, K, rng, thin_order, gate)
            row['thinned'] = read(ab, T, gate); row['thinned list'] = T
        rows.append(row)
        print(run, why, len(K), row['grown']['strict'], row['grown']['knots needed at the top'],
              row.get('thinned', {}).get('knots'), row.get('thinned', {}).get('strict'),
              row.get('thinned', {}).get('knots needed at the top'), dict(refused), row['seconds'], flush=True)
    return rows


if __name__ == '__main__':
    birth, poolk, gate, cad, q, founder, thin_order, runs, seed = sys.argv[1:10]
    cap = int(sys.argv[10]) if len(sys.argv) > 10 else 400
    t0 = time.time()
    rows = grow(birth, poolk, gate != 'none', int(cad), q, founder, thin_order, int(runs),
                int(seed), cap, look=gate == 'look', check=gate != 'gateonly',
                k=int(gate[1:]) if gate[0] == 'k' else None)
    tag = f'grow_{birth}_{poolk}_{gate}_c{cad}_q{q}_{founder}_{thin_order}_{seed}'
    (HERE / 'out' / f'{tag}.json').write_text(json.dumps({'argv': sys.argv[1:], 'seconds': round(time.time() - t0, 1),
                                                          'rows': rows}, indent=1))
    print('wrote', tag, round(time.time() - t0, 1), 's')
