"""peel1.py: a birth order for the second form (at most one law taken up per birth), found backwards.
TAKE-UP-20261202-001.

Forward, under the second form, a held set P (closed: it forces no law of S it lacks) grows by a birth j sharing a pair
with P; the laws then forced, F, number at most one and are taken up; P + j + F is closed again.  Read backwards from a
closed Q (S itself at first), one step removes either
  (A) a law j with Q - j closed (Q - j does not imply j) and j sharing a pair with Q - j: a birth taking nothing up; or
  (B) a law j and a law f, with Q - j - f closed (implying neither j nor f), Q - j - f + j implying f, f's three
      distinctions held by Q - j - f + j, and j sharing a pair with Q - j - f: a birth taking up f.
In (B), Q - j - f + j lies inside the closed Q, so it can force no law outside Q and forces exactly f.  The search stops
when only the start is left, the remaining laws kept connected to the start by shared pairs (an order found, then replayed forwards by reach.py's walk with the fast gate and checked),
or when no step applies (a dead end for this seed; not a proof that none exists).  (A) is tried before (B); in (B) the
partner f is looked for among laws sharing an eight-law set with j (`eight_sets`), then, with 'widen', among all laws
(a heuristic only).
The fast gate is PAIR-TOWER's `order2.Gate` (exact on parts of a faithful stage).
Usage: peel1.py H START FIRST_SEED [TRIES] [widen]"""
import sys, json, random, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
_argv = sys.argv[:]
import tower, order2, reach
sys.argv = _argv


# pairs of T7 laws (by index in tower.T7) equal in two groups, by the group in which they differ (the advisor's
# standing fact of 2026-12-02 in docs/ADVISOR_HIVEMIND.md)
DIFFER = {0: [(3, 4), (2, 5)], 1: [(1, 2), (5, 6)], 2: [(0, 1), (4, 5)]}


def eight_sets(h):
    """every choice of three letter positions, a different group for each, one differing pair at each, and fixed
    letters elsewhere: 8 words, all eight choices of one law from each pair (PAIR-TOWER's 48 at h = 3)"""
    out = set()
    for pos in itertools.combinations(range(h), 3):
        for groups in itertools.permutations(range(3)):
            for pr in itertools.product(*(DIFFER[g] for g in groups)):
                others = [p for p in range(h) if p not in pos]
                for fixed in itertools.product(range(7), repeat=len(others)):
                    words = []
                    for pick in itertools.product((0, 1), repeat=3):
                        w = [0] * h
                        for p, f in zip(others, fixed):
                            w[p] = f
                        for p, pp, k in zip(pos, pr, pick):
                            w[p] = pp[k]
                        idx = 0
                        for x in w:
                            idx = 7 * idx + x
                        words.append(idx)
                    out.add(tuple(sorted(words)))
    return sorted(out)


def peel(h, start, seed, widen=False):
    W0 = reach.Walk(h, start)
    laws = W0.laws; sets = W0.sets; G = order2.Gate(laws)
    pairs_of = W0.pairs_of
    start_set = set(W0.start)
    rng = random.Random(seed)
    eight = {}
    for s in eight_sets(h):
        for x in s:
            eight.setdefault(x, set()).update(s)
    Q = set(range(len(laws)))
    steps = []                                              # backwards: (j, f or None)
    t0 = time.time()
    count = {}
    for i in Q:
        for x in sets[i]:
            count[x] = count.get(x, 0) + 1

    def dist_without(drop):
        """distinctions held by Q minus the laws in drop"""
        less = {}
        for i in drop:
            for x in sets[i]:
                less[x] = less.get(x, 0) + 1
        return {x for x, c in count.items() if c - less.get(x, 0) > 0}

    def remove(i):
        for x in sets[i]:
            count[x] -= 1

    def shares_pair(j, P):
        return any(pairs_of[j] & pairs_of[i] for i in P)

    def implies(P, t):
        return G.implied(sorted(P), t)

    adj = {i: {k for k in range(len(laws)) if k != i and pairs_of[i] & pairs_of[k]} for i in range(len(laws))}

    def connected(P):
        # the remaining laws stay connected by shared pairs to the start, so each can still be born in turn
        seen = set(start_set) & P; stack = list(seen)
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v in P and v not in seen:
                    seen.add(v); stack.append(v)
        return seen == P

    while Q != start_set:
        rest = sorted(Q - start_set, key=lambda _: rng.random())
        done = False
        for j in rest:                                      # (A)
            P = Q - {j}
            if not shares_pair(j, P):
                continue
            if sets[j] <= dist_without((j,)) and implies(P, j):
                continue
            if not connected(P):
                continue
            steps.append((j, None)); Q = P; remove(j); done = True
            break
        if not done:
            for j in rest:                                  # (B)
                near = [f for f in sorted(eight.get(j, ()), key=lambda _: rng.random()) if f in Q and f != j
                        and f not in start_set]
                far = [f for f in rest if f != j and f not in near] if widen else []
                partners = near + far
                for f in partners:
                    P = Q - {j, f}
                    if not shares_pair(j, P):
                        continue
                    D = dist_without((j, f))
                    if not sets[f] <= (D | sets[j]):
                        continue
                    if (sets[j] <= D and implies(P, j)) or (sets[f] <= D and implies(P, f)):
                        continue
                    if not implies(P | {j}, f):
                        continue
                    if not connected(P):
                        continue
                    steps.append((j, f)); Q = P; remove(j); remove(f); done = True
                    break
                if done:
                    break
        if not done:
            return {'height': h, 'start': start, 'seed': seed, 'found': False, 'left': len(Q), 'left set': sorted(Q),
                    'removed': len(steps), 'gate SAT calls': G.calls, 'seconds': round(time.time() - t0, 1)}, None
    events = [(j, [f] if f is not None else []) for j, f in steps[::-1]]
    return {'height': h, 'start': start, 'seed': seed, 'found': True, 'births': len(events),
            'laws taken up': sum(len(f) for _, f in events), 'gate SAT calls': G.calls,
            'seconds': round(time.time() - t0, 1)}, events


def replay(h, start, events):
    """forwards with reach.Walk: each birth shares a pair with the held set, forces exactly what the order says"""
    W = reach.Walk(h, start)
    bad = []
    for k, (j, f) in enumerate(events, 1):
        if j in W.held or not (W.pairs_of[j] & W.pairs):
            bad.append((k, 'illegal')); break
        got = W.forced_if(j)
        if sorted(got) != sorted(f):
            bad.append((k, 'forced', len(got))); break
        W.place(j, got)
    return {'replayed births': len(W.events), 'held at the end': len(W.held), 'whole stage': len(W.held) == len(W.laws),
            'replay problems': bad, 'most taken up at one birth': max((len(f) for _, f in W.events), default=0)}


if __name__ == '__main__':
    h, start, seed = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    tries = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    widen = len(sys.argv) > 5 and sys.argv[5] == 'widen'
    tried = []
    for sd in range(seed, seed + tries):
        res, events = peel(h, start, sd, widen)
        tried.append({k: res[k] for k in ('seed', 'found', 'left') if k in res})
        if events is not None:
            res.update(replay(h, start, events))
            break
    res['seeds tried'] = len(tried); res['least left on a dead end'] = min((t['left'] for t in tried if not t['found']),
                                                                            default=None)
    res['widened partners'] = widen
    print(json.dumps({k: v for k, v in res.items() if k != 'left set'}), flush=True)
    json.dump({**res, 'events': events, 'tried': tried}, open(HERE / f'out/peel1_h{h}_{start}_{seed}.json', 'w'))
