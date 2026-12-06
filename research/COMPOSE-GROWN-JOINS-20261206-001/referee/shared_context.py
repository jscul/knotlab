"""Original-layer test necessary for four causal parts on two common public names.

It ignores physical upper restrictions and only needs the 27 original variables.
The subset search permits every lower omission, extra shared hidden names and every
source orientation, so a shortage of four distinct cuts is a valid exclusion.
"""

from collections import Counter
from itertools import combinations, permutations, product
import json

from pysat.solvers import Glucose4

from replay import base_input, held


def cnf(stage):
    return [[sign*(v+1) for v in k] for k in stage for sign in (-1,1)]


def units(names, bits):
    return tuple((n+1) * (1 if bit else -1) for n,bit in zip(names,bits,strict=True))


def rank(group, limit=4):
    """Largest matching private-name/lower-row; return only up to the target."""
    available={}
    for m,h,cut in group:
        available.setdefault(m,set()).add(cut)
    donor={}
    def assign(name,seen):
        for i in sorted(available[name]):
            if i in seen:
                continue
            seen.add(i)
            if i not in donor or assign(donor[i],seen):
                donor[i]=name
                return True
        return False
    for m in sorted(available):
        assign(m,set())
        if len(donor)==limit:
            break
    return len(donor)


def compatible_sets(board,signed,group):
    """Only needed if a public setting admits a four-name/four-cut matching."""
    for choices in combinations(group,4):
        names=tuple(x[0] for x in choices)
        holes=tuple(x[1] for x in choices)
        if len(set(names))<4 or len({c for _,_,c in choices})<4 or set(names) & set(holes):
            continue
        if not board.solve(assumptions=signed+units(names,(1,1,1,1))):
            continue
        yield choices


def run():
    base=base_input()
    pairs=sorted(set().union(*(set(permutations(p)) for p in held(base))))
    originals=range(27)
    intact=Glucose4(bootstrap_with=cnf(base))
    cuts=[Glucose4(bootstrap_with=cnf(base[:i]+base[i+1:])) for i in range(len(base))]
    totals=Counter()
    hist=Counter()
    possible=[]
    mixed=[]
    try:
        for external in combinations(originals,2):
            choices=[(m,h) for m,h in pairs if not set(external)&{m,h}]
            for values in product((0,1),repeat=2):
                signed=units(external,values)
                forced=[]
                if intact.solve(assumptions=signed):
                    nonempty={m:intact.solve(assumptions=signed+(m+1,)) for m in set(m for m,h in choices)}
                    for m,h in choices:
                        if not nonempty[m]:
                            continue
                        totals["individual_available"]+=1
                        contrary=signed+(m+1,-h-1)
                        if intact.solve(assumptions=contrary):
                            continue
                        totals["individual_hidden_is_forced"]+=1
                        if external==(11,21) and values==(1,1):
                            mixed.append((m,h))
                        for i,cut in enumerate(cuts):
                            if cut.solve(assumptions=contrary):
                                forced.append((m,h,i))
                                totals["specific_releasing_lower"]+=1
                r=rank(forced)
                hist[r]+=1
                if r==4:
                    combinations_left=sorted(set(compatible_sets(intact,signed,forced)))
                    joint=[]
                    for roles in combinations_left:
                        all_measured=signed+tuple(m+1 for m,h,i in roles)
                        releases=[cuts[index].solve(assumptions=all_measured+(-hidden-1,)) for _,hidden,index in roles]
                        joint.append({"roles":roles,"can_flip_hidden_with_all_four_measured_values":releases})
                    possible.append({"external":external,"values":values,"necessary_pairs":forced,
                                     "coexisting_four_different_cuts_and_measured_names":joint})
    finally:
        intact.delete()
        for board in cuts:
            board.delete()
    assert sum(hist.values())==1404 and len(pairs)==152
    assert mixed==[(2,10)]
    all_joint=[roles for row in possible for roles in row["coexisting_four_different_cuts_and_measured_names"]]
    assert len(all_joint)==6 and not any(all(row["can_flip_hidden_with_all_four_measured_values"]) for row in all_joint)
    return {"measured_names":27,"original_roster_size":len(base),"held_original_pairs":len(pairs)//2,
            "all_signed_two_original_contexts":1404,"common_forcing_value":1,
            "other_sign":"complement every participant, including both original context values",
            "screen_counts":dict(totals),"maximum_distinct_measured_names_and_distinct_lower_rows_histogram":dict(sorted(hist.items())),
            "contexts_passing_the_rank_four_necessary_condition":possible,
            "actual_rows_in_six_candidates":{i:base[i] for i in (14,15,16,17,18)},
            "mixed_K_public_11_21_equal_to_the_held_output_sign":mixed}


if __name__=="__main__":
    print(json.dumps(run(),separators=(",",":")))

