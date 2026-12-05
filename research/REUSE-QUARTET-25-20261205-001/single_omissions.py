"""Explain the sealed winner by projecting its parent under each earlier single deletion."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = "IMMEDIATE-JOINT-23-20261204-001"
FIVE = (3, 22, 28, 24, 30)


def projected(laws):
    clauses = []
    for knot in laws:
        literals = [v+1 for v in knot]
        clauses.extend((literals, [-v for v in literals]))
    rows = {}
    with Cadical195(bootstrap_with=clauses) as sat:
        for values in product((0,1), repeat=5):
            fixed = [(v+1)*(1 if bit else -1) for v,bit in zip(FIVE,values,strict=True)]
            if sat.solve(assumptions=fixed):
                state = sum(1 << (i-1) for i in sat.get_model() if i>0)
                assert tuple((state>>v)&1 for v in FIVE) == values
                assert all(len({(state>>v)&1 for v in k}) == 2 for k in laws)
                rows["".join(map(str,values))] = hex(state)
    return rows


def measure(base, births, removed=None):
    parent = base+births
    kept = [law for i,law in enumerate(parent) if i != removed]
    before = projected(kept)
    # All names of the nominated birth are in this projection. Consequently a
    # surviving projected word keeps its literal parent witness unchanged.
    after = {w:state for w,state in before.items() if len({w[0],w[3],w[4]})==2}
    old = {w[:4] for w in before}
    new = {w[:3]+w[4] for w in after}
    assert len({w[:3]+w[4] for w in before})==16
    assert ('0001' in old)==('1110' in old) and ('0000' in new)==('1111' in new)
    assert ('0000' in new)==('00010' in before)
    assert ('1111' in new)==('11101' in before)
    label = None if removed is None else (
        ["starting",removed] if removed<len(base) else ["birth",removed-len(base)+1])
    return {"omitted":label,"knot":None if removed is None else parent[removed],
            "old_missing_words_restore":"0001" in old,"new_missing_words_restore":"0000" in new,
            "before_five_name_witnesses":before,"after_five_names":list(after),
            "possible_30_at_old_0001":[int(w[-1]) for w in before if w[:4]=="0001"],
            "possible_30_at_old_1110":[int(w[-1]) for w in before if w[:4]=="1110"]}


def main():
    primary = next((ROOT/"artifacts"/HERE.name).glob("*/result.json"))
    assert sha256(primary.read_bytes()).hexdigest()=="b8f9c6d8fe79b01526b44d07d6704119fe3c0a0f726fb72b0fb4e8df3f2d5e19"
    winner = json.loads(primary.read_bytes())["winner"]
    assert winner["knot"]==[3,24,30] and winner["axes"]==[3,22,28,30]
    original = next((ROOT/"artifacts"/OLD).glob("*/comparisons/0001-rank-1206/actual.json"))
    assert sha256(original.read_bytes()).hexdigest()=="953647a8bd56a78c02e753ec886cdc3eac477cf14d5c1ba1e8afa601def8ac7d"
    raw = json.loads(original.read_bytes())
    base, births = raw["base"], raw["births"]
    assert len(base)==32 and len(births)==24
    intact = measure(base,births)
    rows = [measure(base,births,i) for i in range(len(base)+len(births))]
    raw_old = [r["omitted"] for r in rows if r["old_missing_words_restore"]]
    raw_new = [r["omitted"] for r in rows if r["new_missing_words_restore"]]
    assert all(x in raw_old for x in raw_new)
    output = {"post_stop":"Fixed registered winner. Each earlier real law is removed separately.",
              "five_name_order":FIVE,"intact":intact,"old_release":raw_old,"new_release":raw_new,
              "old_release_without_new":[x for x in raw_old if x not in raw_new],"rows":rows}
    data = json.dumps(output,separators=(",",":"),sort_keys=True)+"\n"
    path = HERE/"single_omissions.json"
    if path.exists():
        assert path.read_text()==data
    else:
        path.write_text(data)
    print("Old releases:",raw_old,"new releases:",raw_new)


if __name__=="__main__":
    main()
