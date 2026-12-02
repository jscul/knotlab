"""core.py: the self-forcing core left after breaking the eight-law sets, and a smallest self-forcing set inside it.
LEAN-THIRD-20261202-001.  A set of laws is self-forcing when each of its laws is forced by the others in the set; the
union of self-forcing sets is self-forcing, so peeling away laws not forced by the rest finds the largest one (the core).
No birth order can complete a self-forcing set (the gate refuses the prefix before its last law)."""
import sys, json, random, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import tower, order2

laws, n = tower.stage(3)
G = order2.Gate(laws)
words = list(itertools.product(range(7), repeat=3))


def largest_closed(S):
    S = list(S)
    changed = True
    while changed:
        changed = False
        for t in list(S):
            rest = [i for i in S if i != t]
            if not G.implied(rest, t):
                S = rest; changed = True
    return S


def minimal_closed(C, rng):
    C = list(C)
    progress = True
    while progress:
        progress = False
        for x in rng.sample(C, len(C)):
            sub = largest_closed([i for i in C if i != x])
            if sub:
                C = sub; progress = True
                break
    return C


if __name__ == '__main__':
    d = json.load(open(HERE / sys.argv[1]))
    core = d['core']
    rng = random.Random(0)
    M = minimal_closed(core, rng)
    groups = [sorted({laws[i][g] for i in M}) for g in range(3)]
    print('core', len(core), 'a smallest self-forcing set found:', len(M), 'laws; distinctions per group', [len(x) for x in groups])
    print('words (letters = T7 laws at heights 1..3):', [words[i] for i in sorted(M)])
    print('laws:', [laws[i] for i in sorted(M)])
    json.dump({'core size': len(core), 'minimal self-forcing set': sorted(M), 'words': [words[i] for i in sorted(M)],
               'laws': [laws[i] for i in sorted(M)]}, open(HERE / 'out/core_minimal.json', 'w'), indent=1)
