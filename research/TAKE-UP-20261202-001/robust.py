"""robust.py: sets of laws that force themselves even with k + 1 of them missing, and what they cost a growth law.
TAKE-UP-20261202-001.

Call a set C of laws (k+1)-robust when, for every set X of at most k + 1 laws of C, the rest C - X implies every law
of X.  An eight-law set of PAIR-TOWER (any seven force the eighth) is 1-robust.

Lemma (the budget a birth needs).  Under a rule that lays at most k implied knots per birth (k = 0 is the refusing
rule, k = 1 the second form), no growth from a start holding at most |C| - k - 2 laws of C reaches a stage containing a
(k+1)-robust set C.  Proof: let e be the first birth after which the held set contains at least |C| - k - 1 laws of C.
Before e it held at most |C| - k - 2.  After e, with its implied knots laid, it holds C - X for some X of at most
k + 1 laws, which implies X, so it holds all of C.  So e brings at least k + 2 laws of C, of which one is born: at
least k + 1 are laid at e, more than the rule allows.  (For k = 0 this is PAIR-TOWER's eight-law-set argument.)

A union of (k+1)-robust sets is (k+1)-robust (deleting from the union deletes at most as much from each part), so
each stage has a largest one.  It is found by pruning: a law x of the current C stays when no state makes x all equal
with at most k other laws of C broken (one SAT call with a cardinality bound); laws that fail are removed, and the
pruning repeats until nothing fails.  A removed law lies in no (k+1)-robust subset of the current C, so the fixed point
is the largest.

Certificates.  Each removal keeps the solver's state as a witness and checks it by direct evaluation (no solver): the
removed law is all equal and at most k + 1 laws of that round's C are broken, the removed law among them.  The final
set, if not empty, is checked law by law with a second solver (Minisat) and a different cardinality encoding (cardinality networks):
no state makes the law all equal with at most k other laws of the set broken.
Usage: robust.py H K [PATTERN]   (PATTERN from controls.py; T7 by default)"""
import sys, json, time
from pathlib import Path
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
_argv = sys.argv[:]
import tower
sys.argv = _argv


CERT = {'removals': 0, 'witnesses checked by evaluation': 0}


def certify_final(laws, n, k, C):
    """every law of C, with a second solver and cardinality networks: no state makes it all equal with at most k
    other laws of C broken"""
    pool = IDPool(start_from=n + 1)
    sel = {i: pool.id(('s', i)) for i in C}
    cl = []
    for i in C:
        l = laws[i]
        cl.append([-sel[i]] + [x + 1 for x in l]); cl.append([-sel[i]] + [-(x + 1) for x in l])
    card = CardEnc.atmost(lits=[-sel[i] for i in sorted(C)], bound=k + 1, vpool=pool, encoding=EncType.cardnetwrk)
    cl.extend(card.clauses)
    ok = 0
    with Solver(name='m22', bootstrap_with=cl) as s:
        for x in sorted(C):
            ok += not s.solve(assumptions=[-sel[x]] + [-(v + 1) for v in laws[x]])
    return ok


def largest_robust(laws, n, k, C=None):
    C = set(range(len(laws))) if C is None else set(C)
    rounds = []
    while True:
        pool = IDPool(start_from=n + 1)
        sel = {i: pool.id(('s', i)) for i in C}
        cl = []
        for i in C:
            l = laws[i]
            cl.append([-sel[i]] + [x + 1 for x in l]); cl.append([-sel[i]] + [-(x + 1) for x in l])
        # at most k + 1 laws of C broken (x itself is one of them)
        card = CardEnc.atmost(lits=[-sel[i] for i in sorted(C)], bound=k + 1, vpool=pool, encoding=EncType.seqcounter)
        cl.extend(card.clauses)
        fail = []
        Cl = sorted(C)
        with Solver(name='g4', bootstrap_with=cl) as s:
            for x in Cl:
                if s.solve(assumptions=[-sel[x]] + [-(v + 1) for v in laws[x]]):
                    fail.append(x)
                    m = s.get_model()
                    val = lambda v: m[v] > 0
                    broken = [i for i in Cl if val(laws[i][0]) == val(laws[i][1]) == val(laws[i][2])]
                    CERT['removals'] += 1
                    CERT['witnesses checked by evaluation'] += (x in broken and len(broken) <= k + 1
                                                                and not any(val(v) for v in laws[x]))
        rounds.append(len(fail))
        if not fail:
            return sorted(C), rounds
        C -= set(fail)
        if not C:
            return [], rounds


def check_robust(laws, C, k, samples=200, seed=0):
    """direct check on sampled (k+1)-subsets X: C - X implies every law of X (one solver, selectors)"""
    import random, itertools
    rng = random.Random(seed)
    C = sorted(C)
    sel = {i: 100000 + i for i in C}
    cl = []
    for i in C:
        l = laws[i]
        cl.append([-sel[i]] + [x + 1 for x in l]); cl.append([-sel[i]] + [-(x + 1) for x in l])
    ok = 0
    with Solver(name='m22', bootstrap_with=cl) as s:
        for _ in range(samples):
            X = rng.sample(C, k + 1)
            act = [sel[i] for i in C if i not in X]
            ok += all(not s.solve(assumptions=act + [-(v + 1) for v in laws[x]]) for x in X)
    return ok, samples


if __name__ == '__main__':
    h, k = int(sys.argv[1]), int(sys.argv[2])
    pattern = sys.argv[3] if len(sys.argv) > 3 else 'T7'
    t0 = time.time()
    if pattern == 'T7':
        laws, n = tower.stage(h)
    else:
        import controls
        laws, n = controls.stage(controls.PATTERNS[pattern], h)
    C, rounds = largest_robust(laws, n, k)
    out = {'pattern': pattern, 'height': h, 'k': k, 'laws': len(laws), 'largest (k+1)-robust set': len(C),
           'pruning rounds (laws removed)': rounds}
    out['removals'] = CERT['removals']
    out['removals certified by their witness state (direct evaluation)'] = CERT['witnesses checked by evaluation']
    if C:
        out['laws of the set certified with a second solver'] = certify_final(laws, n, k, C)
        good, tot = check_robust(laws, C, k)
        out['sampled (k+1)-subsets X with C - X implying all of X (independent solver)'] = f'{good} of {tot}'
        out['the founder (law 0) in it'] = 0 in C
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out), flush=True)
    json.dump({**out, 'set': C}, open(HERE / (f'out/robust_h{h}_k{k}.json' if pattern == 'T7' else f'out/robust_{pattern}_h{h}_k{k}.json'), 'w'))
