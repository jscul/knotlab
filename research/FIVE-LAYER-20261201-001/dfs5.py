"""dfs5.py: every direct-cover carrier on the five-triple middle layer (covers of any size, from the 37,800 minimal
covers of covers.py) that survives three necessary conditions of growth with one take per birth, up to relabelling;
the survivors go to LAY-TWO's roles.py.  FIVE-LAYER-20261201-001; README.md.

Necessary conditions (each holds for any set of laws of a stage grown under the registered meeting rule, so for every
partial carrier too):
  C1  the take count (LAY-TWO Lemma 1): sum over distinctions of max(0, h - 2) <= n - 2, written per block as
      sum_b (2 D_b - N1_b) >= 2 n + 2, where D_b counts the block's members in use and N1_b those held once; a block not
      yet complete is bounded by 6, a cover not yet chosen adds at least 4 laws;
  C2  the chronology (the ANY-CARRIER referee): the laws can be removed one by one, each removed law holding at most one
      distinction with three or more holders among the laws not yet removed;
  C3  the seeded blocks of four-law covers (the ANY-CARRIER referee): a four-law cover supplies the first and second
      holders of both its members on two of its blocks, no two covers share such a block, and a cover with two blocks
      seeded by other covers cannot bind its triple.  Applied at the end, over every choice of seeded blocks.
Symmetry: a cover is kept only if it is the least among its images under permuting the members of its blocks that no
earlier cover touches (any carrier can be brought to such a form block by block).
Usage: dfs5.py [--limit SECONDS] [--roles]"""
import sys, json, itertools, time
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'LAY-TWO-20261201-001'))
ITEMS = [(a, b, c) for a in range(3) for b in range(3) for c in range(3)]
T = {'t1': (0, 3, 6), 't2': (0, 4, 7), 't4': (1, 3, 7), 't5': (2, 4, 6), 't3': (0, 5, 8)}
ORDER = ['t1', 't2', 't4', 't5', 't3']
DEG = Counter(b for t in T.values() for b in t)
COVERS = [[i for i in range(27) if m >> i & 1] for m in json.load(open(HERE / 'out/covers.json'))['sets']]
PERMS = list(itertools.permutations(range(3)))


def laws_of(t, items):
    return [tuple(3 * t[g] + ITEMS[i][g] for g in range(3)) for i in items]


def canonical_ok(items, free):
    """is this cover least under permuting the slots of the free positions (0, 1, 2 within the triple)?"""
    key = tuple(sorted(ITEMS[i] for i in items))
    for p in itertools.product(*[PERMS if g in free else [(0, 1, 2)] for g in range(3)]):
        img = tuple(sorted(tuple(p[g][it[g]] for g in range(3)) for it in (ITEMS[i] for i in items)))
        if img < key:
            return False
    return True


def holders(laws):
    h = Counter(x for l in laws for x in l)
    return h


def peel(laws):
    rem = list(laws)
    h = holders(rem)
    changed = True
    while rem and changed:
        changed = False
        for l in rem:
            if sum(1 for x in l if h[x] >= 3) <= 1:
                rem.remove(l)
                for x in l: h[x] -= 1
                changed = True
                break
    return not rem


def budget_ok(laws, done_blocks, remaining):
    h = holders(laws)
    n = len(laws)
    total = 0
    for b in range(9):
        if DEG[b] == 0:
            continue
        if b in done_blocks:
            used = [h[3 * b + m] for m in range(3)]
            total += 2 * sum(1 for v in used if v > 0) - sum(1 for v in used if v == 1)
        else:
            total += 6
    return total >= 2 * (n + 4 * remaining) + 2


def seeds_ok(cover_laws):
    """C3 over every choice of two seeded blocks per four-law cover"""
    four = [k for k, ls in cover_laws.items() if len(ls) == 4]
    choices = [list(itertools.combinations(T[k], 2)) for k in four]
    for pick in itertools.product(*choices):
        seeded = {}
        okp = True
        for k, bs in zip(four, pick):
            for b in bs:
                if b in seeded:
                    okp = False
                seeded[b] = k
        if not okp:
            continue
        if all(sum(1 for b in T[k] if b in seeded and seeded[b] != k) <= 1 for k in cover_laws):
            return True
    return not four and True


def run(limit, use_roles):
    t0 = time.time()
    stats = Counter(); survivors = []; c3fail = []
    options = {}
    touched = set()
    for k in ORDER:
        free = {g for g in range(3) if T[k][g] not in touched}
        options[k] = [c for c in COVERS if canonical_ok(c, free)]
        touched |= set(T[k])
        stats['options ' + k] = len(options[k])
    def rec(level, chosen, laws, done):
        if time.time() - t0 > limit:
            stats['cut by time'] += 1
            return
        if level == len(ORDER):
            stats['complete, passing C1 and C2'] += 1
            if not seeds_ok(chosen):
                stats['failed C3'] += 1
                if len(c3fail) < 200000:
                    c3fail.append({k: chosen[k] for k in ORDER})
                return
            survivors.append({k: chosen[k] for k in ORDER})
            return
        k = ORDER[level]
        t = T[k]
        done2 = done | {b for b in range(9) if all(b not in T[j] or j in chosen or j == k for j in T)}
        for c in options[k]:
            new = laws + laws_of(t, c)
            stats['tried at level %d' % level] += 1
            if not budget_ok(new, done2, len(ORDER) - level - 1):
                continue
            if not peel(new):
                stats['failed C2 at level %d' % level] += 1
                continue
            stats['kept at level %d' % level] += 1
            chosen[k] = laws_of(t, c)
            rec(level + 1, chosen, new, done2)
            del chosen[k]
    rec(0, {}, [], set())
    out = {'stats': dict(stats), 'seconds': round(time.time() - t0, 1), 'survivors': len(survivors)}
    if use_roles and survivors:
        import roles
        admitted = []
        for sv in survivors:
            laws = [l for k in ORDER for l in sv[k]]
            res = roles.solve(laws, 'out', 'FLOOR0', rounds=None, census=False, minimize=False)
            stats['roles ' + res['result']] += 1
            if res['result'] != 'unsat':
                admitted.append({'covers': sv, 'result': res['result']})
        out['stats'] = dict(stats); out['admitted'] = admitted
    if use_roles and c3fail:
        # a cross-check of C3: carriers that pass C1 and C2 but fail C3 must also fail the full growth conditions
        import random, roles
        rng = random.Random(20261201)
        sample = rng.sample(c3fail, min(200, len(c3fail)))
        cc = Counter()
        for sv in sample:
            laws = [l for k in ORDER for l in sv[k]]
            cc[roles.solve(laws, 'out', 'FLOOR0', rounds=None, census=False, minimize=False)['result']] += 1
        out['C3 cross-check on a sample of 200 C3 failures (roles.py)'] = dict(cc)
    json.dump({**out, 'survivor_list': survivors[:2000]}, open(HERE / 'out/dfs5.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != 'admitted'}, indent=1))
    return out


if __name__ == '__main__':
    lim = float(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else 3600
    run(lim, '--roles' in sys.argv)
