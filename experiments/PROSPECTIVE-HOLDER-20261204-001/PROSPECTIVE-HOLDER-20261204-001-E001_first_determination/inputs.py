"""Enumerate the original inputs across the sealed determining birth and the observed use."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

from pysat.solvers import Minisat22

from continuation import HERE, OUT, ROOT, SELECTED, read_committed

PRIOR = "LAST-HOLDER-CHANGE-20261204-001"
sys.path.append(str(ROOT / "experiments" / PRIOR / (PRIOR + "-E001_determining_birth")))
from original_inputs import MIXED, ORIGINALS, clauses_for, compute, two_signs


def dump_words(path, rows):
    data = json.dumps(rows, separators=(",", ":")).encode()
    path.write_bytes(gzip.compress(data, mtime=0))
    return sha256(data).hexdigest()


def census(selection, selection_sha):
    out = OUT / "inputs"
    base, births, holder = selection["base"], selection["births"], selection["holder"]
    joined = births[-1]
    old = base + births[:-1]
    if not set(joined) <= {x for law in old for x in law} or holder not in {x for law in old for x in law}:
        raise ValueError("the determining event introduces a new operand; inspect before using this census")
    compute(base, old, holder, joined, out, selection_sha)
    path = out / "summary.json"
    summary = json.loads(path.read_bytes())
    word_rows = json.loads(gzip.decompress((out / "words.json.gz").read_bytes()))
    rows = [[raw, two_signs((left, right), 255), two_signs((left, right), MIXED)] for raw, left, right in word_rows]
    if any(after not in (0, 1, 2) for _, _, after in rows):
        raise ValueError("unresolved holder at the claimed determining birth")
    summary.update(
        listed_words="words.json.gz rows are [raw original input, triple-word mask at holder 0, triple-word mask at holder 1] at the prior stage. Bit 0 of raw input is name 0. Triple bits are read in the displayed determining-knot order, first name most significant.",
        original_inputs_file="original_inputs.json.gz gives [27-bit raw input, before holder mask, after holder mask] for every immediately prior feasible original input, sorted by integer input. Masks 0, 1, 2, 3 mean no value, only 0, only 1 and both. Every unlisted input was already infeasible.",
        original_inputs_uncompressed_sha256=dump_words(out / "original_inputs.json.gz", rows),
        examples={str((before,after)): [f"0x{raw:07x}" for raw, b, a in rows if (b,a)==(before,after)][:3]
                  for before,after in sorted({(b,a) for _,b,a in rows})},
    )
    path.write_text(json.dumps(summary, indent=2) + "\n")


def later(record, record_sha):
    out = OUT / "inputs"
    rows = json.loads(gzip.decompress((out / "original_inputs.json.gz").read_bytes()))
    joined = record["use"] is not None
    stage = record["base"] + (record["births"][:-1] if joined else record["births"])
    stages = [stage, stage + [record["using_knot"]]] if joined else [stage]
    new_rows = []
    holder = record["holder"]
    for laws in stages:
        signs = []
        with Minisat22(bootstrap_with=clauses_for(laws)) as sat:
            for raw, _, mask in rows:
                if not mask:
                    signs.append(0)
                    continue
                pins = [v + 1 if raw & (1 << v) else -(v + 1) for v in ORIGINALS]
                actual = sum(1 << bit for bit in (0,1)
                             if sat.solve(assumptions=[*pins, (holder+1) if bit else -(holder+1)]))
                if actual & ~mask:
                    raise ValueError("a later stage recovered a forbidden holder sign")
                signs.append(actual)
        new_rows.append(signs)
    ledger = [[row[0],row[2],*(part[i] for part in new_rows)] for i,row in enumerate(rows) if row[2]]
    result = {
        "first_use_sha256": record_sha, "has_use": joined, "determined_at": record["determined_at"],
        "absolute_endpoint": len(record["births"]), "at_determination": len(ledger),
        "before_first_use_or_at_end": sum(bool(row[2]) for row in ledger),
        "after_first_use": sum(bool(row[3]) for row in ledger) if joined else None,
        "columns": ["raw_original_input", "holder_mask_at_determination", "holder_mask_before_use_or_at_end"]
                   + (["holder_mask_after_first_use"] if joined else []),
        "transitions": {str(k):v for k,v in sorted(Counter(tuple(row[1:]) for row in ledger).items())},
        "words_file": "followup_inputs.json.gz", "words_uncompressed_sha256": dump_words(out / "followup_inputs.json.gz",ledger),
    }
    (out / "followup.json").write_text(json.dumps(result,indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("at_determination","before_first_use_or_at_end","after_first_use")}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["determination", "followup"])
    parser.add_argument("commit")
    args = parser.parse_args()
    if args.stage == "determination":
        census(*read_committed(SELECTED, args.commit))
    else:
        later(*read_committed(OUT / "continuation/first_use.json", args.commit))


if __name__ == "__main__":
    main()
