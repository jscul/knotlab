"""lean.py: three-layer stages built from the PAIR-TOWER referee's leaner two-layer stages instead of the 49-law
substitution, as the coordinator asked.  LEAN-THIRD-20261202-001.

The lean stages (PAIR-TOWER referee-R1, spare_witness.json): the 35-law stage (every law needed at the top, the top bound
through the states) and the 40-law stage (the seven middle crossings bind the top; every law needed for some crossing,
24 at the top).  Each is a set of words (a, b) of T7 laws at heights 1 and 2, in tower.stage(2) order (the referee's
law indices).  Three-layer pools inside the 343-law stage, word (a, b, c) at index 49a + 7b + c:
  'upper'  {(a, b, c): (a, b) in S}               S as the upper two layers, a full T7 cover under each of its laws
  'lower'  {(a, b, c): (b, c) in S}               T7 at the top, S as the lower two layers under each top law
  'both'   {(a, b, c): (a, b) in S and (b, c) in S}
A pool is a sub-collection of the faithful 343-law stage, so it is faithful exactly when it forces none of the other
laws on distinctions it holds (order2.Gate); an unfaithful pool is replaced by its closure (forced laws added until
none is forced).  For each pool: laws, distinctions held, the readings, laws needed at the top, the self-forcing core;
then third3's group removal from the pool (modes joint and top), seeds 0 to 3, and the backward peel for a birth order.
Usage: lean.py NAME   NAME 35 or 40 (writes out/lean_NAME.json)"""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import third3, core

laws, G, R = third3.laws, third3.G, third3.R
W = json.load(open(ROOT / 'research/PAIR-TOWER-20261202-001/referee-R1/spare_witness.json'))
LEAN = {'35': set(W['top-necessary witness']['law indices in birth order']),
        '40': set(W['every law needed at some specified layer']['law indices in birth order'])}


def pool(S, kind):
    out = []
    for a in range(7):
        for b in range(7):
            for c in range(7):
                if (kind == 'upper' and 7 * a + b in S) or (kind == 'lower' and 7 * b + c in S) or \
                   (kind == 'both' and 7 * a + b in S and 7 * b + c in S):
                    out.append(49 * a + 7 * b + c)
    return out


def forced_outside(K):
    Ks = set(K); D = {x for i in K for x in laws[i]}
    return [t for t in range(len(laws)) if t not in Ks and set(laws[t]) <= D and G.implied(K, t)]


def readings(K):
    D = {x for i in K for x in laws[i]}
    r = {'laws': len(K), 'distinctions held': len(D)}
    r['top bound'] = R.bound(K, R.top)
    for li in (1, 2):
        ts = [t for l, t in R.cross if l == li]
        r['layer %d crossings bound' % li] = '%d of %d' % (sum(R.bound(K, t) for t in ts), len(ts))
    r['joint layers'] = len(D) == 81 and R.ok(K, 'joint')
    if r['top bound']:
        r['laws needed at the top'] = sum(not R.bound([j for j in K if j != i], R.top) for i in K)
    return r


if __name__ == '__main__':
    out = []
    name = sys.argv[1]; S = LEAN[name]
    if True:
        for kind in ('upper', 'lower', 'both'):
            t0 = time.time()
            K = pool(S, kind)
            rec = {'lean stage': name, 'pool': kind, 'pool laws': len(K)}
            added = 0
            while True:
                F = forced_outside(K)
                if not F:
                    break
                K = sorted(set(K) | set(F)); added += len(F)
            rec['laws added by closure'] = added
            rec.update(readings(K))
            C = core.largest_closed(sorted(K))
            rec['self-forcing core'] = len(C)
            runs = []
            if len(rec) and rec['distinctions held'] == 81 and rec['top bound']:
                for mode in ('joint', 'top'):
                    for seed in range(4):
                        res, data = third3.run(seed, mode, K)
                        res['mode'] = mode
                        if not res['stuck'] and 'order' in data:
                            res.update({k: v for k, v in readings(data['kept']).items() if k not in res})
                            res['order'] = data['order']
                        runs.append(res)
                        print(json.dumps({k: v for k, v in res.items() if k != 'order'}), flush=True)
            rec['removal runs'] = runs
            rec['seconds'] = round(time.time() - t0, 1)
            print(json.dumps({k: v for k, v in rec.items() if k != 'removal runs'}), flush=True)
            out.append(rec)
            json.dump(out, open(HERE / ('out/lean_%s.json' % name), 'w'))
