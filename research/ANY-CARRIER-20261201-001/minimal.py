"""minimal.py: every minimal crossing binding of the top (sets of crossing triples on nine free readings that exclude all
64 middle words with at most one 1 per upper group, no proper subset doing so), and every minimal direct cover of one
crossing triple (sets of the 27 raw crossing laws on its nine members that exclude all 64 raw words with at most one 1
per block).  Both are minimal hitting sets of the same 64-by-27 incidence (A crossing triple, or raw law, 'hits' a word
when the word is constant on it).  Then classes up to the symmetries: permuting the three upper groups and the blocks
within each group (bindings), permuting the three blocks and the members within each block (covers)."""
import itertools, json
WORDS = [w for w in itertools.product(*[[None, 0, 1, 2]] * 3)]          # which slot holds the 1 in each group (None: none)
ITEMS = [(a, b, c) for a in range(3) for b in range(3) for c in range(3)]  # slot choice in each group
def hits(item, w):
    vals = [1 if w[g] == item[g] else 0 for g in range(3)]
    return len(set(vals)) == 1
H = [[i for i, it in enumerate(ITEMS) if hits(it, w)] for w in WORDS]
def minimal_hitting_sets():
    out = []
    def rec(chosen, uncovered_idx):
        if not uncovered_idx:
            s = frozenset(chosen)
            if all(any(not (set(H[w]) & (s - {e})) for w in range(len(WORDS))) for e in s):   # minimal
                out.append(s)
            return
        w = min(uncovered_idx, key=lambda w: len(H[w]))
        for e in H[w]:
            if any(e2 < e and e2 in H[w] and e2 not in chosen for e2 in []):
                pass
            new = chosen | {e}
            rec(new, [u for u in uncovered_idx if e not in H[u]])
    rec(frozenset(), list(range(len(WORDS))))
    return sorted(set(out), key=lambda s: (len(s), sorted(s)))
if __name__ == '__main__':
    M = minimal_hitting_sets()
    from collections import Counter
    print('minimal hitting sets by size:', sorted(Counter(len(s) for s in M).items()))
    # symmetry classes: permute groups (S3) and slots within each group (S3^3)
    def canon(s):
        best = None
        for gp in itertools.permutations(range(3)):
            for sp in itertools.product(list(itertools.permutations(range(3))), repeat=3):
                img = tuple(sorted(tuple(sp[g][ITEMS[e][gp[g]]] for g in range(3)) for e in s))
                if best is None or img < best: best = img
        return best
    cls = Counter(); rep = {}
    for s in M:
        c = canon(s); cls[c] += 1; rep.setdefault(c, sorted(ITEMS[e] for e in s))
    print('classes:', len(cls), sorted((len(c), n) for c, n in cls.items()))
    json.dump({'by_size': sorted(Counter(len(s) for s in M).items()), 'sets': [sorted(ITEMS[e] for e in s) for s in M],
               'classes': [{'size': len(c), 'members': n, 'representative': rep[c]} for c, n in cls.items()]},
              open('out/minimal.json', 'w'), indent=1)
