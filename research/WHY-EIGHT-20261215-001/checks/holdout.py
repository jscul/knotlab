"""Literal fillings for the two preregistered nine-name copies, and a smaller pilot."""
from functools import lru_cache
from itertools import combinations, product
import json
import sys
from time import perf_counter
from start import verdict


@lru_cache(None)
def canonical_three(missing):
    # The CLI also minimizes clause width. Avoid that exponential extra
    # operation on a long word by covering all erasures with triples.
    return verdict(3, missing)['is_knot']


def check_slices(r, H):
    seen = set()
    for i in range(0, r, 3):
        group = tuple(range(min(i, r-3), min(i, r-3)+3))
        seen.update(group)
        sections = {}
        for word in H:
            key = word[:group[0]] + word[group[-1]+1:]
            sections.setdefault(key, []).append(tuple(word[k] for k in group))
        for rows in sections.values():
            assert canonical_three(tuple(sorted(rows)))
    assert len(seen) == r
    # Empty missing sections have all completions. Any excluded full word
    # must occur in a nonempty missing section of every enclosing triple.
    assert all(w[:i]+(1-w[i],)+w[i+1:] not in H for w in H for i in range(r))


def check(r, forbidden, positive):
    k = r-2
    binary = (0,1)
    pairs = tuple(product(binary, repeat=2))
    def allowed(u, v):
        return sum(u)+sum(v) not in forbidden

    H = set()
    for w in product(binary, repeat=2*k):
        if not any(allowed(w[:k], p) and allowed(p, w[k:]) for p in pairs):
            H.add(w)
    check_slices(2*k, H)
    assert 0 <= len(H) < 2**(2*k)
    assert bool(H) == positive
    # All four possibilities for each of the next two inputs are tested
    # against each old remainder and (until a failure) each fresh output.
    options = []
    for i,j in combinations(range(k,2*k),2):
        witness = None
        for z in product(binary, repeat=2*k-2):
            old = [z[:i]+(x,)+z[i:j-1]+(y,)+z[j-1:] for x,y in pairs]
            if sum(w in H for w in old) < 2:  # the incoming K2 can exclude at most 2
                continue
            for u in product(binary,repeat=k):
                if not any(w not in H and allowed(p,u) for p,w in zip(pairs,old)):
                    witness = list(z+u)
                    break
            if witness is not None:
                break
        options.append(witness is not None)
    assert all(options) if positive else not any(options)
    return dict(arity=r, forbidden=sorted(forbidden), excluded=len(H),
                projections_checked=2*k, fresh_offers=sum(options), tested=len(options))


if __name__ == '__main__':
    t = perf_counter()
    roster = [(6,{2,4},True)] if 'pilot' in sys.argv else [
        (9,{1,3,6,8},True), (9,{1,8},False), (10,{2,4,6,8},True)]
    runs = [check(*args) for args in roster]
    print(json.dumps(dict(tables=runs, distinct_CLI_sections=canonical_three.cache_info().misses),indent=2))
    print('seconds', perf_counter()-t,file=sys.stderr)
