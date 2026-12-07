"""Find a literal missing word for each archived pairing lacking the two simplest blockers."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pysat.solvers import Solver
from older_words import SOURCE, ROOT, load, bits


def clauses(knots):
    for row in knots:
        pos = [v+1 for v in row]
        yield pos
        yield [-lit for lit in pos]


def read():
    geo = load(SOURCE/"w100-n320-topology.json.gz")
    failures = load(SOURCE/"w100-n320-route-failures.json.gz")
    roster = load(ROOT/geo["original_bank"]["file"])["base"]
    axes = [bits(role["axes"]) for role in geo["fourth_role_spellings"]]
    full = [bits(k) for k in roster]
    at = defaultdict(list)
    for row in roster:
        for h in row:
            at[h].append(bits(set(row)-{h}))
    crosses = [(1 << h, u | v) for h, pairs in at.items() for u,v in combinations(pairs,2) if not u & v]
    skipped = Counter()
    retained = []
    formula = list(clauses(roster))
    with Solver(name="g4", bootstrap_with=formula) as solver, Solver(name="m22", bootstrap_with=formula) as reader:
        for x,i,j,_,_,_ in failures["rows"]:
            joint = axes[i] | axes[j]
            if any(joint & k == k for k in full):
                skipped["complete knot"] += 1
                continue
            if any(not joint & h and joint & v == v for h,v in crosses):
                skipped["opposite forced values"] += 1
                continue
            names = [v for v in range(320) if joint & (1 << v)]
            witness = None
            for t in range(514):
                word = (0 if t==0 else (1 << len(names))-1 if t==1 else
                        int.from_bytes(sha256(f"archived fifth sources|{x},{i},{j}|{t-2}".encode()).digest(),"big"))
                pins = [(v+1) * (1 if word & (1<<b) else -1) for b,v in enumerate(names)]
                if solver.solve(assumptions=pins):
                    continue
                core = sorted(solver.get_core(),key=abs)
                for lit in core[:]:
                    sub = [s for s in core if s != lit]
                    if not solver.solve(assumptions=sub):
                        core = sub
                assert core and not reader.solve(assumptions=core)
                assert not reader.solve(assumptions=[-s for s in core])
                assert all(reader.solve(assumptions=core[:q]+core[q+1:]) for q in range(len(core)))
                witness = {"trial_zero_based":t,"names":[abs(s)-1 for s in core],"values":''.join('1' if s>0 else '0' for s in core)}
                break
            retained.append({"original":x,"pair":[i,j],"width_measured":len(names),"first_missing":witness})
    projections = {}
    with Solver(name="m22", bootstrap_with=formula) as reader:
        for names in {tuple(x["first_missing"]["names"]) for x in retained if x["first_missing"]}:
            missing = []
            for n in range(1<<len(names)):
                word = format(n, f"0{len(names)}b")
                pins = [(v+1)*(1 if bit=="1" else -1) for v,bit in zip(names, word)]
                if not reader.solve(assumptions=pins):
                    missing.append(word)
            projections[",".join(map(str,names))] = missing
    assert len(retained)==18 and skipped=={"complete knot":31792,"opposite forced values":241}
    return {"complete_knot":skipped["complete knot"],"opposite_hidden":skipped["opposite forced values"],
            "distinct_core_projections":projections, "remaining":len(retained),"further_missing":sum(x["first_missing"] is not None for x in retained),"examples":retained,
            "check":"Signed certificates are minimized with Glucose4 and independently checked with Minisat22 on all 397 original knots."}


if __name__=="__main__":
    print(json.dumps(read(),indent=2))
