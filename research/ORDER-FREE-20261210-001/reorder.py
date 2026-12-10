"""New orders of one fixed stage: the same knots, read in another order (the owner's picture: one structure, many readings).

random_order(knots, rng) peels the stage from the end: at each step it removes a knot chosen uniformly among those whose
removal keeps the rest pair-joined and which the rest does not imply, and the forward order is the peeling reversed. Knots marked implied are retested every RETEST removals and whenever nothing
else can be removed, so a knot that stops being implied may wait up to RETEST removals before it can be chosen (a
choice of this re-order law, recorded as a scaffold). By the
gate lemma (proof.md, Lemma 2) every prefix of that order passes the archived gate and every knot after the first holds a
pair held before it. Only knots that are currently implied ever need retesting (a knot the rest does not imply stays so as
knots are removed). Returns None if the peeling gets stuck.

self_implying_core(knots) is the largest set of knots each implied by the rest of the set (empty exactly when the stage
has a single-write order with no held-pair condition): peel every knot the rest does not imply, repeat.
"""
from collections import defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wholes as WH      # noqa: E402
import swap as SW        # noqa: E402


RETEST = 25      # knots marked implied are retested every RETEST removals and whenever no other knot can be removed


def self_implying_core(knots):
    R = [tuple(k) for k in knots]
    while R:
        red = set(WH.redundant(R))
        if len(red) == len(R):
            break
        R = [k for k in R if k in red]
    return R


def _joined_without(R, i, by_pair):
    """Is R without its i-th knot still linked through shared pairs (R is linked)?"""
    alive = len(R) - 1
    if alive <= 1:
        return True
    start = 0 if i != 0 else 1
    seen = {start}; stack = [start]
    while stack:
        a = stack.pop()
        for p in SW.pairs_of(R[a]):
            for b in by_pair[p]:
                if b != i and b not in seen:
                    seen.add(b); stack.append(b)
    return len(seen) == alive


def random_order(knots, rng, retest=RETEST):
    R = [tuple(k) for k in knots]
    implied = set(WH.redundant(R))
    peeled = []
    since = 0
    while len(R) > 1:
        by_pair = defaultdict(list)
        for i, t in enumerate(R):
            for p in SW.pairs_of(t):
                by_pair[p].append(i)
        idx = [i for i, t in enumerate(R) if t not in implied]
        rng.shuffle(idx)
        pick = next((i for i in idx if _joined_without(R, i, by_pair)), None)
        if pick is None and implied:
            implied = set(WH.implied_among(R, sorted(implied))); since = 0
            idx = [i for i, t in enumerate(R) if t not in implied]
            rng.shuffle(idx)
            pick = next((i for i in idx if _joined_without(R, i, by_pair)), None)
        if pick is None:
            return None
        peeled.append(R.pop(pick))
        since += 1
        if implied and since >= retest:
            implied = set(WH.implied_among(R, sorted(implied))); since = 0
    peeled.append(R[0])
    return peeled[::-1]


def birth_ranks(order):
    """Each name's place in the order of first appearance (the order's own birth numbers)."""
    rank = {}
    for k in order:
        for v in sorted(k):
            if v not in rank:
                rank[v] = len(rank)
    return rank


def prefix_names(order, n):
    """The longest prefix of the order with at most n names."""
    out, seen = [], set()
    for k in order:
        if len(seen | set(k)) > n:
            break
        seen |= set(k); out.append(k)
    return out


def pair_order(knots, rng, max_streak=2000):
    """Law A's pair rule read on one fixed stage: start from a uniform knot; draw a uniform held pair and a uniform
    unwritten knot of the stage on it; write it when the stage so far, with it, implies no unwritten knot of the stage
    (Lemma 2: then every prefix passes the gate); otherwise draw again. Only the stage's redundant knots can ever be
    implied. Returns None on a deadlock (every remaining offer refused)."""
    from pysat.solvers import Solver
    T = [tuple(k) for k in knots]
    red = set(WH.redundant(T))
    on_pair = defaultdict(list)
    for k in T:
        for p in SW.pairs_of(k):
            on_pair[p].append(k)
    names = sorted({v for k in T for v in k}); n = max(names) + 1
    s = Solver(name='cadical153')
    nxt = [n + 1]

    def add(k, hard):
        a, b, c = k
        if hard:
            s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
            return None
        x = nxt[0]; nxt[0] += 1
        s.add_clause([a + 1, b + 1, c + 1, x]); s.add_clause([-(a + 1), -(b + 1), -(c + 1), x])
        return x

    first = T[rng.randrange(len(T))]
    order, written, present = [first], {first}, set(first)
    add(first, True)
    held = []
    held_set = set()

    def hold(k):
        for p in SW.pairs_of(k):
            if p not in held_set:
                held_set.add(p); held.append(p)
    hold(first)
    streak = 0
    while len(order) < len(T):
        p = held[rng.randrange(len(held))]
        cands = [k for k in on_pair[p] if k not in written]
        if not cands:
            streak += 1
        else:
            k = cands[rng.randrange(len(cands))]
            after = present | set(k)
            watch = [r for r in red if r not in written and r != k and set(r) <= after]
            ok = True
            if watch:
                x = add(k, False)
                for r in watch:
                    a, b, c = r
                    if not s.solve(assumptions=[-x, -(a + 1), -(b + 1), -(c + 1)]):
                        ok = False
                        break
                s.add_clause([-x] if ok else [x])
                if ok:
                    pass
            else:
                add(k, True)
            if ok:
                order.append(k); written.add(k); present |= set(k); hold(k); streak = 0
                continue
            streak += 1
        if streak >= max_streak:
            # exact: is any offer writable?
            any_ok = False
            for q in held:
                for k in on_pair[q]:
                    if k in written:
                        continue
                    after = present | set(k)
                    watch = [r for r in red if r not in written and r != k and set(r) <= after]
                    if not watch:
                        any_ok = True; break
                    x = add(k, False)
                    good = all(s.solve(assumptions=[-x, -(r[0] + 1), -(r[1] + 1), -(r[2] + 1)]) for r in watch)
                    s.add_clause([x])
                    if good:
                        any_ok = True; break
                if any_ok:
                    break
            if not any_ok:
                s.delete()
                return None
            streak = 0
    s.delete()
    return order
