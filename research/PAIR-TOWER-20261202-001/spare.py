"""spare.py: what the 49-law stage's laws do, and whether a smaller stage the pair rule can grow binds two layers with
every law needed (A339's standard).  PAIR-TOWER-20261202-001.

Part A: for each of the 49 laws, is it needed (its deletion lets an equal word through) at the top, for its own crossing
triple, and for faithfulness of the stage (the registered gate after deleting it)?
Part B: randomised greedy deletion from the 49 laws, keeping every one of the 27 read distinctions held and the top
bound, down to a set from which no law can be deleted.  Each such least set is tested for A339's standard and for the
rule: every law needed at the top (true by construction), every block in a crossing triple that is bound, a pair order
covering it, and the registered faithfulness gate on every prefix of that order.  Seeds 0 to N-1.
Usage: spare.py N"""
import sys, json, random, itertools, time
from pathlib import Path
from collections import Counter
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tower, knots_alone as ka

LAWS, N = tower.stage(2)
MID = [27 + i for i in range(9)]           # 0-based SAT indices of the nine block majorities (var = index + 1)
TOP = [36 + i for i in range(3)]


def base_clauses():
    cl = []
    for out, first in [(27 + i, 3 * i) for i in range(9)] + [(36 + i, 27 + 3 * i) for i in range(3)]:
        for a, b in itertools.combinations(range(first + 1, first + 4), 2):
            cl.extend(([-a, -b, out + 1], [a, b, -(out + 1)]))
    return cl


SEL0 = 100


def solver():
    s = Solver(name='g4', bootstrap_with=base_clauses())
    for i, l in enumerate(LAWS):
        s.add_clause([-(SEL0 + i)] + [x + 1 for x in l]); s.add_clause([-(SEL0 + i)] + [-(x + 1) for x in l])
    return s


def top_bound(s, keep):
    act = [SEL0 + i for i in keep]
    return not s.solve(assumptions=act + [-(t + 1) for t in TOP]) and not s.solve(assumptions=act + [t + 1 for t in TOP])


def triple_bound(s, keep, trip):
    act = [SEL0 + i for i in keep]
    return not s.solve(assumptions=act + [-(t + 1) for t in trip]) and not s.solve(assumptions=act + [t + 1 for t in trip])


CROSS = [(27 + a, 27 + b, 27 + c) for a in range(3) for b in range(3, 6) for c in range(6, 9)]


def faithful(laws):
    V = max(max(t) for t in laws) + 1
    return bool(ka.read_law_sat(V, sorted(laws), ka.LAWS['NAE']).get('faithful'))


def part_a(s):
    allk = list(range(len(LAWS)))
    rows = []
    for i in allk:
        rest = allk[:i] + allk[i + 1:]
        own_word = i // 7                          # the upper law this raw law realises
        trip = tuple(27 + 3 * g + (tower.T7[own_word][g] - 3 * g) for g in range(3))
        rows.append({'law': i, 'upper law': own_word, 'needed at the top': not top_bound(s, rest),
                     'needed for its own crossing triple': not triple_bound(s, rest, trip),
                     'stage faithful without it': faithful([LAWS[j] for j in rest])})
    return rows


def part_b(s, seeds):
    held = Counter(x for l in LAWS for x in l)
    out = Counter(); found = []
    for seed in range(seeds):
        rng = random.Random(seed)
        keep = list(range(len(LAWS)))
        h = Counter(held)
        progress = True
        while progress:
            progress = False
            for i in rng.sample(keep, len(keep)):
                if any(h[x] == 1 for x in LAWS[i]):
                    continue
                trial = [j for j in keep if j != i]
                if top_bound(s, trial):
                    keep = trial
                    for x in LAWS[i]: h[x] -= 1
                    progress = True
                    break
        key = tuple(sorted(keep))
        out['least sets'] += 1
        blocks_in_bound = {b for t in CROSS if triple_bound(s, keep, t) for b in t}
        all_blocks = len(blocks_in_bound) == 9
        laws = [LAWS[i] for i in keep]
        order, connected = tower.pair_order(laws)
        seq, _ = tower.relabel(laws, order) if connected else (None, None)
        ok_gate = connected and all(faithful(seq[:k]) for k in range(1, len(seq) + 1))
        out['every block in a bound crossing triple'] += all_blocks
        out['pair order covers it'] += connected
        out['every prefix faithful'] += ok_gate
        out['all three'] += all_blocks and connected and ok_gate
        if all_blocks and connected and ok_gate and key not in {tuple(f['laws']) for f in found}:
            found.append({'seed': seed, 'laws': list(key), 'size': len(key)})
        out['sizes ' + str(len(key))] += 1
    return dict(out), found


if __name__ == '__main__':
    t0 = time.time()
    s = solver()
    A = part_a(s)
    summ = {'needed at the top': sum(r['needed at the top'] for r in A),
            'needed for own crossing triple': sum(r['needed for its own crossing triple'] for r in A),
            'needed for neither': sum(not r['needed at the top'] and not r['needed for its own crossing triple'] for r in A),
            'stage stays faithful without it': sum(r['stage faithful without it'] for r in A),
            'needed at the top, by upper law': dict(Counter(r['upper law'] for r in A if r['needed at the top']))}
    print(json.dumps(summ, indent=1), flush=True)
    B, found = part_b(s, int(sys.argv[1]) if len(sys.argv) > 1 else 200)
    print(json.dumps(B, indent=1), 'found', len(found), flush=True)
    json.dump({'part A': A, 'part A summary': summ, 'part B': B, 'part B found': found, 'seconds': round(time.time() - t0, 1)},
              open(HERE / 'out/spare.json', 'w'), indent=1)
