"""Enumerate the original inputs across the sealed determining birth and the observed use."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
import sys

from pysat.solvers import Minisat22

from continuation import OUT, ROOT, SELECTED, read_committed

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
    labels = ["absent", "0", "1", "0 or 1"]
    lines = ["Original input   Holder before   Holder after",
             "Name 0 is the least significant bit. Each input listed was feasible before the birth.", ""]
    for word, before, after in rows:
        lines.append(f"0x{word:07x}        {labels[before]:7}         {labels[after]}")
    (out / "original_input_readings.txt").write_text("\n".join(lines) + "\n")
    summary.update(
        listed_words="words.json.gz rows are [raw original input, triple-word mask at holder 0, triple-word mask at holder 1] at the prior stage. Bit 0 of raw input is name 0. Triple bits are read in the displayed determining-knot order, first name most significant.",
        original_inputs_file="original_inputs.json.gz gives [27-bit raw input, before holder mask, after holder mask] for every immediately prior feasible original input, sorted by integer input. Masks 0, 1, 2, 3 mean no value, only 0, only 1 and both. Every unlisted input was already infeasible.",
        original_inputs_uncompressed_sha256=dump_words(out / "original_inputs.json.gz", rows),
        examples={str((before,after)): [f"0x{raw:07x}" for raw, b, a in rows if (b,a)==(before,after)][:3]
                  for before,after in sorted({(b,a) for _,b,a in rows})},
    )
    original_operands = [name for name in joined if name in ORIGINALS]
    original_patterns = {}
    for raw, before, after in rows:
        pattern = "".join(str((raw >> name) & 1) for name in original_operands)
        counts = original_patterns.setdefault(pattern, {"before": 0, "survived": 0, "lost": 0, "ambiguous_before": 0})
        counts["before"] += 1
        counts["survived"] += bool(after)
        counts["lost"] += not after
        counts["ambiguous_before"] += before == 3
    summary["joined_original_names"] = original_operands
    summary["by_joined_original_values"] = dict(sorted(original_patterns.items()))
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
    if joined:
        prior_names = {name for law in stage for name in law}
        fresh_names = sorted(set(record["using_knot"]) - prior_names)
        result["new_distinctions_at_use"] = {}
        with Minisat22(bootstrap_with=clauses_for(stages[-1])) as sat:
            for name in fresh_names:
                by_mask = Counter()
                for word, _, _, after_mask in ledger:
                    if after_mask:
                        pins = [v + 1 if word & (1 << v) else -(v + 1) for v in ORIGINALS]
                        attainable = sum(1 << bit for bit in (0, 1)
                                         if sat.solve(assumptions=[*pins, name + 1 if bit else -(name + 1)]))
                        if not attainable:
                            raise ValueError("a surviving original input has no value for the fresh distinction")
                        by_mask[attainable] += 1
                result["new_distinctions_at_use"][name] = {
                    "only_zero": by_mask[1], "only_one": by_mask[2], "both": by_mask[3],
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
