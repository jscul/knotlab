"""Rebuild the registered terminal-36 role frame and replay its fixed ranks."""

from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from math import comb, isqrt
from random import Random
import sys
from time import process_time

from audit import HERE, ROOT, digest, read

sys.path.insert(0, str(ROOT / "research/GROWN-LOWER-SUPPLY-20261206-001/referee"))
from lower_supply import Snapshot, leaf_pins, merged, unrestricted_sources


ARTIFACTS = ROOT / "artifacts/ALTERNATE-THINNINGS-20261206-001C/ALTERNATE-THINNINGS-20261206-001C-E001_native4"


def collapse(sources):
    grouped = defaultdict(set)
    for (public, word, feeds), cuts in sources:
        ordered = sorted(zip(feeds, cuts, strict=True))
        feeds, cuts = tuple(zip(*ordered, strict=True))
        grouped[public, word, feeds].add(cuts)
    return tuple((source,tuple(sorted(grouped[source]))) for source in sorted(grouped))


def bits(names):
    return sum(1 << n for n in set(names))


def masks(pins):
    return bits(n for n,b in pins if not b), bits(n for n,b in pins if b)


def parents_on(s, distinct_sources):
    counts = Counter()
    tokens = defaultdict(set)
    parents = []
    prepared = []
    for i, (source, _) in enumerate(distinct_sources):
        public, word, feeds = source
        signs = tuple(zip(public,word,strict=True))
        for sign in signs:
            tokens[sign].add(i)
        prepared.append((signs, bits(public), bits(m for m,_ in feeds), bits(h for _,h in feeds)))
    for i, (left, cuts_l) in enumerate(distinct_sources):
        signs, p, m, h = prepared[i]
        partners = (tokens[signs[0]] | tokens[signs[1]])
        for j in sorted(j for j in partners if j > i):
            counts["source_pair_visits"] += 1
            right, cuts_r = distinct_sources[j]
            _, q, n, k = prepared[j]
            public, measured = p | q, m | n
            if public.bit_count() != 3 or measured.bit_count() not in (3,4) or measured & public:
                continue
            if (h|k) & (measured|public):
                continue
            fixed = merged(leaf_pins(left),leaf_pins(right))
            if fixed is None:
                continue
            counts["compatible_old_parent_roles"] += 1
            if not s.permits(fixed):
                counts["unrealizable_old_parent_pins"] += 1
                continue
            feeds = left[2]+right[2]
            hidden = tuple(f[1] for f in feeds)
            wants = tuple(merged(fixed, ((x,0),(hidden[r^1],1))) for r,x in enumerate(hidden))
            hold_masks = [c for pair in feeds if len(c:=s.donors[tuple(sorted(pair))])==1]
            avoid = set().union(*hold_masks)
            found = 0
            for a,b in product(cuts_l,cuts_r):
                cuts = a+b
                if len(set(cuts)) != 4 or any(cut in avoid for cut in cuts):
                    continue
                if not all(s.permits(want,cut) for want,cut in zip(wants,cuts,strict=True)):
                    continue
                parents.append((fixed,public,feeds,hidden,cuts))
                found += 1
            counts["four_cause_parent_rows"] += found
            counts["old_parent_roles_without_distinct_crossed_returns"] += not found
    return counts, parents


def ranked(parents):
    groups = defaultdict(list)
    variants = []
    for fixed, public, feeds, hidden, cuts in parents:
        cutmask = bits(cuts)
        for dropped in (None,*sorted({m for m,_ in feeds})):
            keep = tuple((v,b) for v,b in fixed if v != dropped)
            zero,one = masks(keep)
            index = len(variants)
            variants.append((zero|one,zero,one,cutmask,dropped,hidden,cuts))
            for pin in keep:
                if public & (1 << pin[0]):
                    groups[pin].append(index)
    edges, populations, total = [], [], 0
    for (v,_), g in sorted(groups.items()):
        size=comb(len(g),2)
        if size:
            total += size
            populations.append((1<<v, g))
            edges.append(total)
    return variants,edges,populations,total


def drawn(s, variants, ends, populations, total, recipe):
    @lru_cache(maxsize=32768)
    def pin_tuple(zero,one):
        if zero & one:
            return None
        union, result = zero|one, []
        while union:
            b = union & -union
            union ^= b
            result.append((b.bit_length()-1,int(bool(one&b))))
        return tuple(result)

    @lru_cache(maxsize=65536)
    def cut_possible(zero,one,cut):
        row = knots[cut]
        return s.permits(pin_tuple(zero|row,one),cut) or s.permits(pin_tuple(zero,one|row),cut)

    def returns(variant,zero,one):
        _,_,_,_,dropped,hidden,cuts = variant
        if dropped is None:
            return all(cut_possible(zero|(1<<hidden[i]),one|(1<<hidden[i^1]),cut) for i,cut in enumerate(cuts))
        return all(cut_possible(zero,one,cut) for cut in cuts)

    knots=tuple(bits(row) for row in s.roster)
    rng=Random(int(recipe["role_seed_sha256"],16))
    found=Counter()
    for _ in range(recipe["nominal_draws"]):
        rank=rng.randrange(total)
        bucket=bisect_right(ends,rank)
        local=rank-(ends[bucket-1] if bucket else 0)
        shared,pop=populations[bucket]
        j=(1+isqrt(1+8*local))//2
        u,v=variants[pop[local-comb(j,2)]],variants[pop[j]]
        if u[0] & v[0] != shared:
            found["wrong_measured_overlap"] += 1
            continue
        if u[3] & v[3]:
            found["repeated_lower_cut"] += 1
            continue
        found["eight_different_cuts"] += 1
        zero,one = u[1]|v[1],u[2]|v[2]
        if not s.permits(pin_tuple(zero,one)):
            found["no_intact_original"] += 1
        elif not returns(u,zero,one) or not returns(v,zero,one):
            found["some_cut_failed"] += 1
        else:
            found["signed_eight"] += 1
    return found


def main():
    started = process_time()
    archived = read(ARTIFACTS/"roles-terminal.json.gz")
    assert archived["n"] == 36 and archived["source_search"]["all_opened"] and archived["parent_index"]["index_exhausted"]
    s = Snapshot({"physical_name_for_original_index":archived["physical_name_for_original_index"],"roster":archived["base"],
                  "roster_sha256":digest(archived["base"]),"physical_roster_sha256":archived["physical_roster_sha256"]})
    try:
        counts, sources = unrestricted_sources(s, sorted(s.donors))
        assert all(archived["source_counts"][k] == v for k,v in counts.items())
        distinct = collapse(sources)
        assert len(distinct) == archived["first_sources"]
        print("first sources",len(distinct),round(process_time()-started,3),flush=True)
        parent_counts, parents = parents_on(s, distinct)
        assert parent_counts == archived["parent_counts"]
        print("parents",len(parents),round(process_time()-started,3),flush=True)
        variants, ends, populations,total = ranked(parents)
        assert len(variants) == archived["role_variants"] and total == archived["eight_role_search"]["nominal_population"]
        ranks = drawn(s,variants,ends,populations,total,archived["eight_role_search"])
        assert ranks == archived["eight_role_search"]["counts"]
    finally:
        s.close()
    result = {"n":36,"source_counts":counts,"parent_counts":parent_counts,"nominal_population":total,
              "variants":len(variants),"ranks_drawn":archived["eight_role_search"]["nominal_draws"],"rank_counts":ranks,
              "cpu_seconds":round(process_time()-started,3)}
    (HERE/"terminal_census.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
