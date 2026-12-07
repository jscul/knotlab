"""Independently replay a positive native paid receipt using the pre-existing referee kernels."""

from argparse import ArgumentParser
from contextlib import redirect_stdout
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import process_time


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAST = ROOT / "research/GROWN-LOWER-SUPPLY-20261206-001D/referee"
sys.path.insert(0, str(PAST))
import paid_winner as signed
from proof_paid_stages import Audit

DEFAULT = HERE.parents[1] / "ROUGH-JOINS-AND-CLOSINGS-20261206-001A/paid/rough-01-47/01.json.gz"


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def bind(path):
    data = read(path)
    assert data["paid_top"] and data["new_growth_draws"] in (0, False)
    winner = data["results"][0]["top"]["winner"]
    top = winner["proposal"]
    moves = tuple(map(signed.canonical, top["tape"]))
    lower = tuple(map(tuple, winner["paid"]["literal"]["intact"]["stage"][:-len(moves)]))
    assert signed.digest(lower) == data["base_sha256"]
    source = data["source_receipt"]
    original = ROOT / source["path"]
    assert sha256(original.read_bytes()).hexdigest() == source["sha256"]
    if data["roster_id"].startswith("rough-"):
        tape = read(original)["knots"]
        n = data["n"]
        end = next(i+1 for i, t in enumerate(tape) if n-1 in t)
        assert tuple(map(tuple, tape[:end])) == lower
        assert end == source["first_prefix_with_n"]
    elif source.get("target") == "thinned":
        growth = json.loads(original.read_bytes())
        snap, = [entry for entry in growth["snapshots"] if entry["target_sizes"] == ["thinned"]]
        assert tuple(map(tuple, snap["roster"])) == lower
        assert snap["physical_name_for_original_index"] == source["physical_name_for_original_index"]
    jobs = []
    for i, entry in enumerate(winner["both_paid_parents"]):
        p = entry["physical_parent"]
        jobs.append((f"parent_{i}", tuple(map(signed.canonical, p["moves"])), tuple(p["axes"]),
                     entry["signed"], entry["paid"], None, p["leaf_checks"]))
    jobs.append(("top", moves, tuple(top["axes"]), winner["raw"], winner["paid"], top["parents"], ()))
    return data, lower, jobs


def check(path, mode):
    started = process_time()
    data, lower, jobs = bind(path)
    summary = {"receipt": str(path.relative_to(ROOT)), "sha256": sha256(path.read_bytes()).hexdigest(),
               "n": data["n"], "lower_knots": len(lower), "lower_sha256": signed.digest(lower), "mode": mode}
    stages = Audit()
    for label, tape, axes, section, paid, parents, leaves in jobs:
        if mode == "pilot" and label != "parent_0":
            continue
        if mode == "native":
            with redirect_stdout(sys.stderr):
                stages.paid(paid, lower, tape, label)
            continue
        verified = signed.control(data["n"], lower, tape, axes, section, paid, parents)
        checked_leaves = []
        for (start, end, measured, lost, cuts), witnesses in zip(leaves, section.get("first_joins", ()), strict=True):
            measured = tuple(measured)
            made = lower + signed.laws(tape[start:end])
            assert signed.table_matches(made[:-1], measured, []) == 32
            assert signed.table_matches(made, measured, sorted(lost)) == 30
            for cut in cuts:
                erased = made[:cut] + made[cut+1:]
                for word, state in zip(lost, witnesses["returns"][str(cut)], strict=True):
                    bits = int(state, 16)
                    assert signed.valid(bits, erased) and not signed.valid(bits, [lower[cut]])
                    assert signed.output(bits, measured) == word
            checked_leaves.append({"axes": measured, "lower_cuts": cuts, "lost": lost})
        summary[label] = {"upper_births": len(tape), "axes": axes, "checked_leaves": checked_leaves,
                          "signed_and_paid": verified}
    if mode == "native":
        summary["full_prefix_ternary_audit"] = dict(stages.counts)
    summary["cpu_seconds"] = round(process_time()-started, 3)
    return summary


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--path", type=Path, default=DEFAULT)
    p.add_argument("--mode", choices=("pilot", "signed", "native"), default="signed")
    args = p.parse_args()
    print(json.dumps(check(args.path.resolve(), args.mode), indent=2))
