"""reach.py: do the rules reach the substitution tower's stages, from one knot and from the stage one height lower?
TAKE-UP-20261202-001.

The tower (PAIR-TOWER-20261202-001, `tower.py`): S_h is T7, the seven-law first layer the pair rule grows from one
knot, substituted into itself; 7^h laws on 3^(h+1) distinctions.  The fast gate (PAIR-TOWER's `order2.py`, exact when
the whole stage S is faithful): a part P of S, read on its own distinctions, forces exactly the laws of S outside P
whose three distinctions P holds and which P implies; it has no tie, no frozen distinction and no bond of another
shape.  So under the taking-up rule a birth onto a part of S takes up laws of S only.

Rules:
  take   every forced law is taken up (the simplest form);
  take1  at most one forced law is taken up per birth; a birth forcing two or more is refused (the second form);
  refuse a birth forcing any law is refused (the registered rule).
Starts:
  knot   the founder law 0 (all letters the first law of T7);
  below  the copy of S_(h-1) inside S_h: the 7^(h-1) laws whose last letter is the first law of T7.
Orders:
  bfs    births in the breadth-first pair order from the start (`tower.pair_order`), skipping laws already held;
  greedy at each step the first candidate, by a seeded rank, that shares a pair with a held knot and that the rule
         keeps (for take1 and refuse, which refuse some births).

Checks on the way (all stages for h <= 2, every CHECK-th birth for h = 3): the exact reader of `takeup.py` on the
stage just after the birth (its forced triples equal the fast gate's, no tie and no bond of another shape), the
registered gate after the uptake, each taken-up law implied by the born laws alone (an independent solver), and for
stages on at most 22 distinctions the allowed states before and after the uptake, by brute force.
Usage: reach.py H RULE START ORDER [SEED] [CHECK]"""
import sys, json, random, itertools, time
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
_argv = sys.argv[:]
import takeup as tk
import tower, order2
sys.argv = _argv


class Walk:
    def __init__(self, h, start):
        self.h = h
        self.laws, self.n = tower.stage(h)
        self.G = order2.Gate(self.laws)
        self.sets = [set(l) for l in self.laws]
        self.pairs_of = [set(itertools.combinations(sorted(l), 2)) for l in self.laws]
        if start == 'knot':
            self.start = [0]
        else:
            # words whose last letter is law 0 of T7: index = 7 * (word prefix) + 0
            self.start = [i for i in range(len(self.laws)) if i % 7 == 0]
        self.held = set(self.start); self.born = list(self.start); self.taken = []
        self.dist = set().union(*(self.sets[i] for i in self.start))
        self.pairs = set().union(*(self.pairs_of[i] for i in self.start))
        self.events = []

    def forced_if(self, j):
        """laws of S outside held + j, inside the distinctions held after j's birth, implied by held + j"""
        d2 = self.dist | self.sets[j]
        P = list(self.held) + [j]
        return [t for t in range(len(self.laws)) if t not in self.held and t != j and self.sets[t] <= d2
                and self.G.implied(P, t)]

    def place(self, j, forced):
        self.held.add(j); self.born.append(j); self.dist |= self.sets[j]; self.pairs |= self.pairs_of[j]
        for t in forced:
            self.held.add(t); self.taken.append(t); self.pairs |= self.pairs_of[t]
        self.events.append((j, list(forced)))

    def candidates(self):
        return [j for j in range(len(self.laws)) if j not in self.held and self.pairs_of[j] & self.pairs]


def names(walk, idx):
    """distinction names by first appearance along the births, as the rule's world names new distinctions"""
    name = {}
    for i in walk.born:
        for x in sorted(walk.laws[i], key=lambda x: (x not in name, x)):
            name.setdefault(x, len(name))
    return name


def check_step(walk, k, j, forced, held_before):
    """the exact reader and the registered gate at one birth (stage = held_before + j, then + forced)"""
    name = {}
    for i in list(held_before) + [j]:
        for x in walk.laws[i]:
            name.setdefault(x, len(name))
    V = len(name)
    rn = lambda l: tuple(sorted(name[x] for x in l))
    before = [rn(walk.laws[i]) for i in list(held_before) + [j]]
    r = tk.Reader(V, before).read()
    fast = sorted(rn(walk.laws[t]) for t in forced)
    after = before + fast
    born_only = [rn(walk.laws[i]) for i in walk.born] + [rn(walk.laws[j])]       # j is placed after this check
    row = {'birth': k, 'distinctions': V, 'reader forced = fast gate': r['forced'] == fast,
           'no tie, no other shape': not r['ties'] and not r['twisted'] and r['native'],
           ('registered gate after uptake' if V <= 100 else 'faithful after uptake (exact reader; registered gate too slow)'):
               tk.registered(V, after) if V <= 100 else tk.Reader(V, after).read()['faithful'],
           'each taken-up law implied by born laws (independent solver)': all(tk.implied(V, born_only, t) for t in fast)}
    if V <= 22 and fast:
        row['states unchanged by the uptake (brute force)'] = tk.states_brute(V, before) == tk.states_brute(V, after)
    return row


def run(h, rule, start, order, seed=0, check=1):
    t0 = time.time()
    W = Walk(h, start)
    rng = random.Random(seed)
    rank = {i: rng.random() for i in range(len(W.laws))}
    if order == 'bfs':
        # breadth-first pair order from the start set
        seq = list(W.start); rest = set(range(len(W.laws))) - set(seq); i = 0
        while i < len(seq):
            for j in sorted(rest):
                if len(W.sets[seq[i]] & W.sets[j]) == 2:
                    seq.append(j); rest.discard(j)
            i += 1
        assert not rest
        queue = [j for j in seq if j not in W.held]
    checks = []; refused = []; stuck = False; k = 0; implied_all = True
    while len(W.held) < len(W.laws):
        if order == 'bfs':
            j = next((x for x in queue if x not in W.held), None)
            if j is None:
                break
            assert W.pairs_of[j] & W.pairs
            f = W.forced_if(j)
            ok = not f if rule == 'refuse' else (len(f) <= 1 if rule == 'take1' else True)
            if not ok:
                refused.append({'birth': k + 1, 'law': j, 'forced': len(f)})
                stuck = True
                break
        else:
            cands = sorted(W.candidates(), key=lambda x: rank[x])
            j = None
            for c in cands:
                f = W.forced_if(c)
                if (rule == 'take') or (rule == 'take1' and len(f) <= 1) or (rule == 'refuse' and not f):
                    j = c; break
            if j is None:
                stuck = True
                break
        k += 1
        held_before = list(W.born) + list(W.taken)
        if h <= 2 or k % check == 0:
            checks.append(check_step(W, k, j, f, held_before))
        if f:                                   # every uptake: implied by the born laws alone (independent solver)
            B = [W.laws[i] for i in W.born] + [W.laws[j]]
            implied_all &= all(tk.implied(W.n, B, W.laws[t]) for t in f)
        W.place(j, f)
    up = Counter(len(f) for _, f in W.events)
    out = {'height': h, 'rule': rule, 'start': start, 'order': order, 'seed': seed, 'laws of the stage': len(W.laws),
           'distinctions': W.n, 'start laws': len(W.start), 'births': len(W.events),
           'laws taken up': len(W.taken), 'laws held at the end': len(W.held),
           'reached the whole stage': len(W.held) == len(W.laws), 'stuck or refused': stuck,
           'first refusal (bfs)': refused[0] if refused else None,
           'births by number of laws taken up': {str(a): b for a, b in sorted(up.items())},
           'gate SAT calls': W.G.calls, 'checked births': len(checks),
           'every taken-up law implied by the born laws (independent solver)': implied_all,
           'checks all pass': all(all(v for kk, v in c.items() if kk not in ('birth', 'distinctions')) for c in checks),
           'seconds': round(time.time() - t0, 1)}
    return out, {'checks': checks, 'events': W.events, 'start set': W.start}


if __name__ == '__main__':
    h, rule, start, order = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    check = int(sys.argv[6]) if len(sys.argv) > 6 else 10
    out, detail = run(h, rule, start, order, seed, check)
    print(json.dumps(out), flush=True)
    json.dump({**out, **detail}, open(HERE / f'out/reach_h{h}_{rule}_{start}_{order}_{seed}.json', 'w'))
