"""order.py: search for a legal birth order of the height-H tower stage under the pair rule in which every prefix passes
the registered faithfulness gate.  PAIR-TOWER-20261202-001.

Greedy with a stated preference: at each step the candidates are the laws not yet placed that share a pair with a placed
law; they are tried in the order of a key (nested: the law's word of T7 indices; or random with a seed), and the first
whose addition keeps the stage faithful is placed.  A step where no candidate passes stops the attempt (the rule would
retry other proposals; here that means no order of this greedy kind continues).
Usage: order.py H KEY [SEED]   KEY in nested, random"""
import sys, json, random, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tower, knots_alone as ka


def faithful(laws):
    names = {}
    for l in laws:
        for x in l:
            names.setdefault(x, len(names))
    T = sorted(tuple(sorted(names[x] for x in l)) for l in laws)
    return bool(ka.read_law_sat(len(names), T, ka.LAWS['NAE']).get('faithful'))


def search(h, key, seed=0):
    laws, n = tower.stage(h)
    words = list(itertools.product(range(7), repeat=h))
    rng = random.Random(seed)
    rank = {i: (words[i] if key == 'nested' else rng.random()) for i in range(len(laws))}
    placed = [0]; pairs = set(itertools.combinations(sorted(laws[0]), 2)); rest = set(range(1, len(laws)))
    checks = 0; t0 = time.time()
    while rest:
        cands = sorted((j for j in rest if any(p in pairs for p in itertools.combinations(sorted(laws[j]), 2))), key=lambda j: rank[j])
        ok = None
        for j in cands:
            checks += 1
            if faithful([laws[i] for i in placed + [j]]):
                ok = j; break
        if ok is None:
            return {'height': h, 'key': key, 'seed': seed, 'placed': len(placed), 'of': len(laws), 'stuck': True,
                    'candidates at the stuck step': len(cands), 'gate checks': checks, 'seconds': round(time.time() - t0, 1),
                    'order': placed}
        placed.append(ok); rest.discard(ok); pairs |= set(itertools.combinations(sorted(laws[ok]), 2))
    return {'height': h, 'key': key, 'seed': seed, 'placed': len(placed), 'of': len(laws), 'stuck': False, 'gate checks': checks,
            'seconds': round(time.time() - t0, 1), 'order': placed}


if __name__ == '__main__':
    h, key = int(sys.argv[1]), sys.argv[2]
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    res = search(h, key, seed)
    print(json.dumps({k: v for k, v in res.items() if k != 'order'}), flush=True)
    json.dump(res, open(HERE / ('out/order_h%d_%s_%d.json' % (h, key, seed)), 'w'))
