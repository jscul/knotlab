"""Reconstruct the finite leaf conditions used in the every-depth induction."""
from itertools import product
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import os
import subprocess
import sys
from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LOWER = REPO / "research/ROUGH-WEAVE-20261206-001A/samples/seed_01.json.gz"
PARENT = REPO / "research/ROUGH-JOINS-AND-CLOSINGS-20261206-001A/paid/rough-01-47/01.json.gz"


def nae(solver, variables):
    solver.add_clause(variables)
    solver.add_clause([-i for i in variables])


def mask(model, size):
    positives = {v for v in model if v > 0}
    return sum(1 << n for n in range(size) if n+1 in positives)


def possible(rows, axes, values):
    with Glucose4() as solver:
        for row in rows:
            nae(solver, [v+1 for v in row])
        pins = [v+1 if bit else -v-1 for v, bit in zip(axes, values)]
        return solver.solve(assumptions=pins)


def free_earlier_output(rows, shared, companion, output, offset=47):
    # Four assignments share every original name. Each owns its grown names.
    with Glucose4() as solver:
        def variable(v, arm):
            return v+1 if v < offset else v+1+arm*(1+output-offset)
        for arm, (p, g) in enumerate(product([0, 1], repeat=2)):
            for row in rows:
                nae(solver, [variable(v, arm) for v in row])
            for v, bit in [(companion, p), (output, g)]:
                var = variable(v, arm)
                solver.add_clause([var if bit else -var])
        out = {}
        for sign in [0, 1]:
            var = shared+1
            assert solver.solve(assumptions=[var if sign else -var])
            original = mask(solver.get_model(), offset)
            actual = [int(bool(original & (1 << v))) for v in range(offset)]
            assert all(possible(rows, [*range(offset), companion, output],
                                [*actual, p, g]) for p, g in product([0, 1], repeat=2))
            out[str(sign)] = hex(original)
        return out


def main():
    with gzip.open(PARENT, "rt") as fp:
        receipt = json.load(fp)
    assert receipt["source_receipt"]["sha256"] == hashlib.sha256(LOWER.read_bytes()).hexdigest()
    with gzip.open(LOWER, "rt") as fp:
        lower = json.load(fp)["knots"][:54]
    leaf = receipt["results"][0]["top"]["winner"]["both_paid_parents"][0]["physical_parent"]
    born = [[*payer, third] for payer, third, _ in leaf["moves"]]
    rows = lower+born
    shared, entry, end = 4, 33, 45
    companion, output = 49, 53
    assert all(companion in r for r in rows if output in r)
    assert all(shared not in payer for payer, third, fresh in leaf["moves"])
    assert all(entry not in r and end not in r for r in born)
    axes = leaf["axes"]
    words = {''.join(map(str,bits)) for bits in product([0,1], repeat=len(axes))
             if not possible(rows, axes,bits)}
    assert words == set(leaf["losses"]) and len(words)==2
    assert all(possible(rows[:-1],axes,bits) for bits in product([0,1], repeat=len(axes)))
    signed = {}
    for word in sorted(words):
        bits = list(map(int, word)); held=1-bits[-1]
        assert not possible(rows, [*axes[:-1],companion], [*bits[:-1],held])
        cuts = {}
        for cut in leaf['cuts']:
            cut_rows = rows[:cut]+rows[cut+1:]
            assert possible(cut_rows,axes,bits)
            cuts[str(cut)]=lower[cut]
        signed[word] = dict(surviving_output=held, compelled_companion=1-held, physical_lower_returns=cuts)
    # Malformed controls. Reinstating the real close blocks the return just
    # checked on the otherwise identical single-cut word. A common donor
    # makes the proposed later write discard a word on an unwritten triple.
    small = [[0,1,2],[0,1,3],[2,3,4]]
    assert possible(small[:-1],[0,1,4],[0,0,0])
    assert not possible(small,[0,1,4],[0,0,1])
    assert possible(small[:-1],[0,1,4],[0,0,1])
    assert not possible(small,[0,1,4],[1,1,0])
    return dict(lower_sha256=hashlib.sha256(LOWER.read_bytes()).hexdigest(),
                parent_sha256=hashlib.sha256(PARENT.read_bytes()).hexdigest(),
                axes=axes,output=output,companion=companion,shared=shared,
                all_four_pairs_at_one_original=free_earlier_output(rows,shared,companion,output),
                intact_before=128,intact_after=128-len(words),controls=signed,
                common_donor_negative={"outside_axes":[0,1,4],"lost":["001","110"]})


def canonical(axes, lost):
    names = [f"n{x}" for x in axes]
    clauses = [" ".join(("-" if bit == "1" else "") + name
                        for bit, name in zip(word, names, strict=True)) for word in lost]
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", ";".join(clauses),
               "--loops", *names[:-1], "--contact", names[-1], "--json"]
    report = json.loads(subprocess.check_output(command, text=True,
                                                env=dict(os.environ, PYTHONPATH=str(REPO/"tools"))))
    allowed = report.pop("allowed")
    assert report["is_knot"] and report["loss_on_erasure"] and report["coexistence"]
    assert len(allowed) == (1 << len(axes)) - 2 and not set(lost).intersection(allowed)
    return dict(report, words_after=len(allowed), excluded=lost)


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    parser.add_argument("--canonical", action="store_true", help="Check the seven- and twelve-name projections with KnotLab.")
    args=parser.parse_args()
    result = main()
    if args.canonical:
        stage = "FIFTH-JOIN-TAIL-20261206-001D"
        receipt = REPO/"artifacts"/stage/(stage+"-E001_separated_joins")/"depth3"/"result.json"
        depth3 = json.loads(receipt.read_bytes())
        result = {"base": canonical(result["axes"], list(result["controls"])),
                  "depth3": canonical(depth3["axes"], depth3["lost_words"])}
    answer=json.dumps(result,indent=2,sort_keys=True)+"\n"
    if args.output:
        args.output.write_text(answer)
    else:
        print(answer,end="")
