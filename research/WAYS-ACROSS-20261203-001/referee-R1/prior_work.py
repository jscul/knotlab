"""Rerun the five declared searches, the gate and an independent object search."""
import ast
from itertools import permutations, product
import json
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
TRACK = [sys.executable, "-B", "scripts/track.py"]
READ_ME = STUDY / "README.md"


def run_track(args):
    before = perf_counter()
    result = subprocess.run(TRACK + args, cwd=ROOT, capture_output=True, text=True)
    return result, round(perf_counter() - before, 3)


def named_list(path, name):
    for stmt in ast.parse(path.read_text()).body:
        if isinstance(stmt, ast.Assign) and isinstance(stmt.targets[0], ast.Name):
            if stmt.targets[0].id == name:
                return ast.literal_eval(stmt.value)
    raise ValueError(name)


def seven_knot_renaming():
    old = named_list(STUDY.parent / "PAIR-TOWER-20261202-001/tower.py", "T7")
    new = set(named_list(STUDY.parent / "TIE-EVERY-20261203-001/tieevery.py", "T7F"))
    for order in permutations(range(3)):
        for labels in product(permutations(range(3)), repeat=3):
            renamed = {tuple(labels[g][k[order[g]] % 3] for g in range(3)) for k in old}
            if renamed == new:
                return {"old group for each new group": order, "new labels of its old members": labels,
                        "matching triples": len(new)}
    raise AssertionError("No renaming found")


def main():
    gate, sec = run_track(["objects-gate", str(READ_ME.relative_to(ROOT))])
    data = {"gate": {"exit": gate.returncode, "output": (gate.stdout + gate.stderr).strip(),
                     "seconds": sec}, "queries": []}
    registered = re.findall(r'track\.py objects "([^"]+)"', READ_ME.read_text())
    assert len(registered) == 5
    for query in registered + ["shared covers repeated substitution"]:
        args = ["objects", query, "--until", "2026-12-03", "--exclude", STUDY.name, "--json"]
        result, sec = run_track(args)
        result.check_returncode()
        hits = json.loads(result.stdout)
        data["queries"].append({"query": query, "declared": query in registered, "seconds": sec,
                                **{k: [r["id"] for r in records] for k, records in hits.items()}})
    data["same seven-knot cover up to renaming"] = seven_knot_renaming()
    data["earlier sources"] = {
        "research/KNOTS-WITHIN-REACH-20261125-001/definitions.md": "Lemma R, item 8, already states birth round equals holder steps for these successful laws.",
        "research/SERIAL-REPAIRS-20261120-001/present_proof.md": "Earlier recovery of ordinary rounds from shortest steps through the birth history.",
        "research/WIDENING-ROSTERS-20261125-001/rosters.md": "The starting chains, cap threshold, counts and steps on the same whole rosters are already proved.",
        "research/RULER-GROWN-20261128-001/README.md": "Twice the witnessed steps, with the offshoot exception for the specified mutually sharing start knots.",
        "research/LAW-OR-HISTORY-20261128-001/decision.md": "The different bond-distance reading on the same roster pairs. Cited in the decision, absent from the prior-work section.",
        "research/TWO-STACK-20261130-001/referee-R1/substitution.md": "Earlier proof of 2^h holders per distinction on all powers of the first cover.",
        "research/ONE-HELD-20261202-001/proof.md": "Also states the exact all-height 2^h holder count for the first cover.",
        "research/LEAN-TOWER-20261203-001/decision.md": "Earlier unchecked prediction that the first-cover powers have greatest steps at most three, direction 4.",
        "research/LEAN-REFUSE-20261203-001/decision.md": "Repeats the unchecked three-step bound, direction 3.",
        "research/PAIR-TOWER-20261202-001/tower.py": "The same seven-knot powers after the verified renaming.",
        "research/TAKE-UP-20261202-001/decision.md": "Reads the complete seven-knot powers and what the growth rule takes.",
        "research/SELF-COVER-20261202-001/decision.md": "The first-cover powers and their growth under per-knot substitution.",
        "research/COPY-COVER-20261202-001/decision.md": "The first-cover power is a control for the copying rule.",
        "research/HELD-TIE-20261203-001/decision.md": "The same 48-knot tied layer and its written substitution.",
        "research/THIN-TIE-20261203-001/decision.md": "The same tied layer and fourth power of the first cover used as controls.",
        "proofs/SIMPLEX-GASKETS-20261029-001A/SIMPLEX-GASKETS-20261029-001A-P001_the_standing_wave_reproduces_itself_on_every_sierpinski_simplex/proof.md": "Corollary 7 includes the drawn three-copy control at d=2, k=2 and its log(3)/log(2) similarity degree.",
    }
    assert all((ROOT / name).is_file() for name in data["earlier sources"])
    (HERE / "prior_work.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
