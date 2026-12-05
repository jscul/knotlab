"""Direct verification and singleton-deletion census on the selected four names."""
import json
import subprocess
import sys
from itertools import product
from pathlib import Path

from pysat.solvers import Cadical195

from explain import OUT, ROOT, assign, clauses, mixed

NAMES = (3, 22, 28, 24)
WORDS = tuple(product((0, 1), repeat=4))


def witness_table(stage):
    table = {}
    with Cadical195(bootstrap_with=clauses(stage)) as solver:
        for bits in WORDS:
            if solver.solve(assumptions=assign(NAMES, bits)):
                model = sum(1 << (lit-1) for lit in solver.get_model() if lit > 0)
                assert all(mixed(model, knot) for knot in stage)
                assert tuple((model >> x) & 1 for x in NAMES) == bits
                table["".join(map(str, bits))] = hex(model)
    return table


def exclude_by_forcing(stage, bits):
    state = dict(zip(NAMES, bits, strict=True))
    steps = []
    while True:
        count = len(state)
        for index, knot in enumerate(stage):
            known = [state[v] for v in knot if v in state]
            if len(set(known)) != 1:
                continue
            if len(known) == 3:
                return {"steps": steps,"conflict": knot,"index": index}
            if len(known) == 2:
                v, = [name for name in knot if name not in state]
                state[v] = 1-known[0]
                steps.append({"index": index,"knot": knot,"forced": [v, state[v]]})
        if len(state) == count:
            raise ValueError("A forbidden word needs a different exclusion certificate")


def canonical():
    prog = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf",
            "x3 x22 x28 ~x24;~x3 ~x22 ~x28 x24", "--loops", "x3", "x22", "x28",
            "--contact", "x24", "--json"]
    return json.loads(subprocess.check_output(prog, cwd=ROOT / "tools"))


def main():
    j = json.loads((OUT / "result.json").read_bytes())
    raw = json.loads((ROOT / j["winner"]["raw"]["file"]).read_bytes())
    base, births = raw["base"], raw["births"]
    stage = base + births
    before, after = witness_table(stage[:-1]), witness_table(stage)
    missing = sorted(before.keys() - after.keys())
    assert len(before) == 16 and missing == ["0001","1110"]
    denied = {word:exclude_by_forcing(stage, tuple(map(int, word))) for word in missing}
    lower, grown = [], []
    for i, knot in enumerate(stage):
        cut = stage[:i] + stage[i+1:]
        table = witness_table(cut)
        assert table.keys() in (before.keys(), after.keys())
        if table.keys() == before.keys():
            item = {"index":i if i < len(base) else i-len(base)+1,"knot":knot,
                    "restored_assignments":{w:table[w] for w in missing}}
            (lower if i < len(base) else grown).append(item)
    check = canonical()
    assert check["is_knot"] and check["minimum_width"] == 4
    assert set(check["allowed"]) == after.keys()
    result = {"post_stop":True,"basis":"actual stage through 24, each singleton erased with all other laws retained",
              "names":NAMES,"prefix23":before,"winning24":after,"forced_exclusions":denied,
              "starting_knots_tested":len(base),"later_births_tested":len(births),"starting_omissions_reopening_the_relation":lower,
              "birth_omissions_reopening_the_relation":grown,"canonical_check":check}
    path = OUT / "unpinned.json"
    data = json.dumps(result,indent=2)+"\n"
    if path.exists():
        assert path.read_text()==data
    else:
        path.write_text(data)
    print(json.dumps({k:[r["index"] for r in result[k]] for k in
                      ("starting_omissions_reopening_the_relation","birth_omissions_reopening_the_relation")}))

if __name__ == "__main__":
    main()
