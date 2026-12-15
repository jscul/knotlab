"""Sum distinct role choices and shuffles at a fixed complete family age."""

from fractions import Fraction
from itertools import combinations
from math import comb, prod
from pathlib import Path
import json


HERE = Path(__file__).resolve().parent


def price(direct):
    file = "triple.json" if direct else "paired-QD.json"
    case = json.loads((HERE/file).read_text())
    rows = case["tape"]
    common = [(60,16),(20,20),(6,24),(1,28)]
    if direct:
        common += [(1,2),(15,6),(6,10),(36,14)]
    common += [(36,32),(15,28),(6,32),(1,36)]
    q = [(15,6),(6,10),(36,14)]
    d = [(10,40),(15,44),(6,48),(36,52),(10,56),(3,38),*q]
    assert [s for _,s in common+q+d] == [r["acting_part"] for r in rows[9:]]
    total = Fraction()
    named = prod(Fraction(2,(18+4*i)*(s-1)) for i,(_,s) in enumerate(common+q+d))
    assert named == Fraction(case["per_target"]["D"]["source_window"]["joint_named_family_price"])
    for positions in combinations(range(12),3):
        q_steps,d_steps = iter(q),iter(d)
        following = [next(q_steps) if j in positions else next(d_steps) for j in range(12)]
        total += prod(Fraction(2*count,(18+4*i)*(s-1)) for i,(count,s) in enumerate(common+following))
    multiplicity = comb(12,3)*prod(count for count,_ in common+q+d)
    assert total == multiplicity*named
    # The physical control uses consecutive *global* draws, including every other part.
    parts = [8]
    global_pair_control = Fraction(1)
    for row in rows:
        global_pair_control /= sum(comb(s,2) for s in parts)
        parts = row["sizes_after"]
    return {"family_age":len(rows)-9,"fresh_copies":3 if direct else 2,
            "common_role_counts_and_acting_sizes":common,"Q_local":q,"D_local":d,
            "shuffles":comb(12,3),"named_tapes":multiplicity,"one_named_family_price":named,
            "class_price":total,"first_moment_contribution":(3 if direct else 2)*total,
            "one_global_seed_price_name_first":case["seed_price"],
            "one_global_seed_price_uniform_legal_pairs":global_pair_control}


if __name__ == "__main__":
    results = {k:price(v) for k,v in (("two",False),("three",True))}
    for k,r in results.items():
        print(k,r["class_price"],float(r["class_price"]),r["first_moment_contribution"])
    (HERE/"prices.json").write_text(json.dumps(results,indent=2,default=str)+"\n")
