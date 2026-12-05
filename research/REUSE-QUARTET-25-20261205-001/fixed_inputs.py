"""Count complete starting inputs on the two affected sectors of the fixed winner."""
import json
from pathlib import Path

from pysat.solvers import Cadical195

from single_omissions import HERE, ROOT, OLD


def impose(names, values):
    return [(name+1)*(1 if bit else -1) for name,bit in zip(names,values,strict=True)]


def formula(laws):
    return [[sign*(v+1) for v in k] for k in laws for sign in (1,-1)]


def inputs(laws, observed):
    """One blocker per original assignment, leaving all four grown names free."""
    original = tuple(range(27))
    states = {}
    with Cadical195(bootstrap_with=formula(laws)) as sat:
        while sat.solve(assumptions=observed):
            model = set(sat.get_model())
            bits = tuple(name+1 in model for name in original)
            value = sum(1<<name for name in original if bits[name])
            whole = sum(1<<i for i in range(31) if i+1 in model)
            assert value not in states and all(len({whole>>i&1 for i in k})==2 for k in laws)
            states[value] = whole
            sat.add_clause([-v for v in impose(original,bits)])
    return states


def main():
    original = next((ROOT/"artifacts"/OLD).glob("*/comparisons/0001-rank-1206/actual.json"))
    archive = json.loads(original.read_bytes())
    base, births = archive["base"], archive["births"]
    assert {v for k in base for v in k} == set(range(27))
    assert births[18] == [15,25,30] and births[-1] == [5,22,28]
    prior = base+births
    new = [3,24,30]
    fixed = json.loads(next((ROOT/"artifacts"/HERE.name).glob("*/result.json")).read_bytes())["winner"]
    assert fixed["knot"] == new and fixed["axes"] == [3,22,28,30]
    output = []
    with Cadical195(bootstrap_with=formula(prior+[new])) as after:
        for x in (0,1):
            sector = impose((3,22,28),(x,x,x))
            before = {h:inputs(prior,sector+impose((30,),(h,))) for h in (0,1)}
            assert all(before.values()) and not set(before[0]).intersection(before[1])
            for h,members in before.items():
                surviving = []
                for raw,state in sorted(members.items()):
                    assert (raw>>25)&1 == 1-h and (raw>>24)&1 == x
                    if h==x:
                        assert (raw>>15)&1 == (raw>>25)&1 == 1-x
                    assignment = impose(range(27),tuple((raw>>i)&1 for i in range(27)))
                    if after.solve(assumptions=assignment):
                        surviving.append(raw)
                assert set(surviving)==(set(members) if h!=x else set())
                output.append({"retained_3_22_28":str(x)*3, "before_holder_30":h,
                               "value_of_starting_25":1-h,"original_inputs":len(members),
                               "original_inputs_with_any_post25_extension":len(surviving),
                               "original_input_hex":list(map(hex,sorted(members))),
                               "one_complete_pre25_witness":hex(next(iter(members.values())))})
    path=HERE/"fixed_inputs.json"
    data=json.dumps({"post_stop":"same scored birth and intact real history; all 27 original distinctions fixed in the extension test",
                     "reading":[3,22,28,30],"cohorts":output},indent=2)+"\n"
    if path.exists():
        assert data==path.read_text()
    else:
        path.write_text(data)
    for row in output:
        print(row["retained_3_22_28"],row["before_holder_30"],row["original_inputs"],row["original_inputs_with_any_post25_extension"])


if __name__=="__main__":
    main()
