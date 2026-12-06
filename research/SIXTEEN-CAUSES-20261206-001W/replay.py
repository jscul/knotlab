"""Verify every reported two-pair alternate set directly on the original chronological histories."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import os
import subprocess
import sys

from pysat.solvers import Minisat22


HOME = Path(__file__).resolve().parent
ROOT = HOME.parents[1]
SOURCE = "GROWN-LOWER-SUPPLY-20261206-001D"
DATA = ROOT / "artifacts" / SOURCE / (SOURCE + "-E001_older_words")
STUDY = HOME.name[:-1]
RECEIPTS = ROOT / "artifacts" / (STUDY+"B") / (STUDY+"B-E001_additional_readings") / "sweep/results.jsonl.gz"


def load(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def missing(stage, axes):
    clauses = [[s * (v+1) for v in row] for row in stage for s in (1,-1)]
    holes = set()
    with Minisat22(bootstrap_with=clauses) as solver:
        for word in range(2**len(axes)):
            bits = f"{word:0{len(axes)}b}"
            if not solver.solve(assumptions=[(v+1)*(2*int(b)-1) for v,b in zip(axes,bits,strict=True)]):
                holes.add(bits)
    return holes


def verify(entry, outgoing, incoming, expected_before, expected_after):
    path = ROOT / entry["receipt"]
    assert sha256(path.read_bytes()).hexdigest() == entry["receipt_sha256"]
    paid = load(path)
    bound = paid["input_bindings"]["live_original_screen"]
    lower_path = ROOT / bound["path"]
    assert sha256(lower_path.read_bytes()).hexdigest() == bound["sha256"]
    source = load(lower_path)
    result, = paid["results"]
    board = result["top"]["winner"]
    assert paid["paid_top"] and board["paid"]["passes"] and board["independent"]["passes"]
    proposal = board["proposal"]
    physical = list(source["base_source"]["physical_name_for_original_index"])
    stage = [tuple(sorted(physical[v] for v in row)) for row in source["base"]]
    lower_count = len(stage)
    births = []
    for payer, third, fresh in proposal["tape"]:
        if fresh:
            assert third == len(physical)
            physical.append(max(physical)+1)
        else:
            assert third < len(physical)
        pair = {physical[v] for v in payer}
        row = tuple(sorted(pair | {physical[third]}))
        assert len(row) == 3 and row not in stage and any(pair <= set(old) for old in stage)
        births.append({"payer":sorted(pair), "third":physical[third], "fresh":fresh})
        stage.append(row)
    original_axes = {physical[v] for v in proposal["axes"]}
    assert outgoing in original_axes and incoming not in original_axes
    assert incoming in {v for row in stage[:-1] for v in row}
    axes = sorted((original_axes - {outgoing}) | {incoming})
    old, new = missing(stage[:-1], axes), missing(stage, axes)
    assert old == set(expected_before) and new == set(expected_after)
    assert old <= new and len(new) == 4
    mask = (1 << len(axes)) - 1
    words = {int(w, 2) for w in new}
    assert words == {mask ^ w for w in words}
    # On a one-letter deletion, both extensions cannot be missing. The same holds on smaller sets.
    assert all((w ^ (1 << i)) not in words for w in words for i in range(len(axes)))
    labels = [f"x{v}" for v in axes]
    expression = ";".join(" ".join(("-" if b=="1" else "") + label for label,b in zip(labels,w,strict=True)) for w in sorted(new))
    command = [sys.executable, "-B","-m","knotlab","check","--cnf",expression,"--loops",*labels[:-1],"--contact",labels[-1],"--json"]
    verdict = json.loads(subprocess.check_output(command, env=dict(os.environ,PYTHONPATH=str(ROOT/"tools")), cwd=ROOT))
    assert verdict["is_knot"] and verdict["minimum_width"] == len(axes)
    assert len(verdict["allowed"]) == (1 << len(axes)) - 4 and not new.intersection(verdict["allowed"])
    return dict(history=entry["case_id"],lower_knots=lower_count, original_names=len(source["base_source"]["physical_name_for_original_index"]),
                upper_births=len(births),closing_birth=births[-1],replaced_original=outgoing,new_measured_name=incoming,
                axes=axes,allowed_before=2**len(axes)-len(old),allowed_after=2**len(axes)-len(new),
                missing_before=sorted(old),missing_after=sorted(new),newly_missing=sorted(new-old),
                full_one_letter_deletions=len(axes),canonical_knot=True,minimum_width=verdict["minimum_width"],
                paid_history=entry["receipt"],lower_source=bound["path"],
                input_sha256={entry["receipt"]:entry["receipt_sha256"],bound["path"]:bound["sha256"]})


def main():
    ledger = {r["case_id"]:r for r in load(DATA/"paid_native/rollup.json.gz")["wins"]}
    rows = []
    enrolled = set()
    with gzip.open(RECEIPTS,"rt") as saved:
        for line in saved:
            item = json.loads(line)
            case = item["case"]
            assert case in ledger and case not in enrolled and item["status"] == "ok"
            enrolled.add(case)
            signed = item["result"]
            labels = signed["original_name_map"]
            def physical(i):
                return labels[i] if i<len(labels) else max(labels)+1+i-len(labels)
            for swap in signed["swaps"]:
                if swap.get("K1_K2_K3") and len(swap["after_missing"]) == 4:
                    rows.append(verify(ledger[case], physical(swap["dropped"]), physical(swap["added"]),
                                       swap["before_missing"], swap["after_missing"]))
    assert len(enrolled) == len(ledger) == 214
    same_birth = [row for row in rows if not row["missing_before"]]
    assert len(rows)==19 and len({r["history"] for r in rows})==11
    assert len(same_birth)==10 and len({r["history"] for r in same_birth})==8
    rows.sort(key=lambda r:(r["history"],r["replaced_original"],r["new_measured_name"]))
    (HOME/"verified.json").write_text(json.dumps({"census_sha256":sha256(RECEIPTS.read_bytes()).hexdigest(),
                                                 "incidences":rows},indent=2)+"\n")
    print("Replayed",len(rows),"proper two-pair readings and",len(same_birth),"full-to-four transitions.")

if __name__ == "__main__":
    main()
