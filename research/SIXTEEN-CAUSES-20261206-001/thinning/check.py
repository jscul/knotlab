"""Test whether the sixteen rows that a spelling needs already forbid a joint original word."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, islice, product
from pathlib import Path
from time import perf_counter
import gzip
import json

from pysat.solvers import Minisat22


HOME = Path(__file__).resolve().parent
ROOT = HOME.parents[2]
OLD = "GROWN-LOWER-SUPPLY-20261206-001D"
ARCHIVE = ROOT / "artifacts" / OLD / (OLD + "-E001_older_words")


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


@dataclass(frozen=True)
class Role:
    spelling: tuple
    tracked: frozenset
    causes: frozenset
    paid: bool = False


def archived():
    table = read(ARCHIVE / "paid_native/rollup.json.gz")["by_file"]
    roles = {}
    rows = mapping = None
    for name, item in table.items():
        if item["roster"] != "stream-2-thinned":
            continue
        record = read(ARCHIVE / name)
        signed, = record["passing_candidates"]
        raw = tuple(frozenset(row) for row in record["base"])
        ids = tuple(record["base_source"]["physical_name_for_original_index"])
        if rows is not None:
            assert rows == raw and mapping == ids
        rows, mapping = raw, ids
        idx = tuple(signed["physical_variant_indices"])
        causes = frozenset(feed["lower_index"] for p in signed["parents"]
                           for leaf in p["first_joins"] for feed in leaf["feeds"])
        tracked = frozenset(dict(signed["signed_original_pins"]))
        assert idx not in roles and len(causes) == 8
        roles[idx] = Role(idx, tracked, causes, item["disposition"] == "existence_witness")
    assert len(roles) == 796 and sum(r.paid for r in roles.values()) == 203
    return roles, rows, mapping


def short_certificate(axes, causes, rows):
    """Return an explicit forbidden subword and the one or two rows proving it."""
    for index in sorted(causes):
        if rows[index] <= axes:
            return "one retained cause", [index], [(v, 0) for v in sorted(rows[index])]
    previous = defaultdict(list)
    for index in sorted(causes):
        outside = rows[index] - axes
        if len(outside) != 1:
            continue
        unseen, = outside
        pair = rows[index] & axes
        for earlier, other in previous[unseen]:
            if pair.isdisjoint(other):
                word = [(v, 0) for v in sorted(other)] + [(v, 1) for v in sorted(pair)]
                return "two retained causes", [earlier, index], word
        previous[unseen].append((index, pair))
    return "no one- or two-row certificate in the required sixteen", [], []


def certified_pairs(ordered, rows, names, limit=None):
    count = Counter()
    examples = {}
    stream_hash = sha256()
    units_measured = 0
    clock = perf_counter()
    compatible = ((a, b) for a, b in ordered
                  if len(a.tracked & b.tracked) == 1 and a.causes.isdisjoint(b.causes))
    for a, b in islice(compatible, limit):
        causes = a.causes | b.causes
        assert len(causes) == 16
        axes = a.tracked | b.tracked
        kind, used, literals = short_certificate(axes, causes, rows)
        if used:
            # Independently reject both signed words with just the credited rows in the certificate.
            clauses = [[sign*(v+1) for v in rows[i]] for i in used for sign in (-1,1)]
            assumptions = [v+1 if value else -(v+1) for v,value in literals]
            with Minisat22(bootstrap_with=clauses) as solver:
                assert not solver.solve(assumptions=assumptions)
                assert not solver.solve(assumptions=[-l for l in assumptions])
        count[kind] += 1
        input_key = [list(a.spelling), list(b.spelling)]
        stream_hash.update(json.dumps([input_key, kind, used], separators=(",", ":")).encode()+b"\n")
        if kind not in examples:
            examples[kind] = {
                "physical_spellings": input_key, "required_lower_row_indices": sorted(causes),
                "measured_physical_names": sorted(names[v] for v in axes),
                "certificate_indices": used,
                "certificate_rows_in_physical_names": [sorted(names[v] for v in rows[i]) for i in used],
                "forbidden_pins_in_physical_names": [[names[v], value] for v,value in literals],
            }
        units_measured += 1
    return {"eligible_pairs_checked": units_measured, "counts": dict(count),
            "ordered_digest": stream_hash.hexdigest(), "examples": examples,
            "elapsed_seconds": round(perf_counter()-clock, 6)}


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--new-roles", type=Path, help="Frozen native enrollment.json.gz.")
    p.add_argument("--stop-after", type=int, default=50000)
    p.add_argument("--output", type=Path, required=True)
    args=p.parse_args()
    old, rows, names=archived()
    paid=sorted((r for r in old.values() if r.paid),key=lambda r:r.spelling)
    calibration=certified_pairs(combinations(paid,2),rows,names,10)
    out={"lower_names":len(names),"lower_knots":len(rows),"ten_old_pairs_timing":calibration["elapsed_seconds"],
         "old_paid_paid":certified_pairs(combinations(paid,2),rows,names)}
    assert out["old_paid_paid"]["eligible_pairs_checked"]==475
    if args.new_roles:
        source=read(args.new_roles)
        def from_enrollment(item):
            v = item["proof"]
            return Role(tuple(v["physical_variant_indices"]), frozenset(dict(v["signed_original_pins"])),
                        frozenset(receipt["lower_index"] for receipt in v["cut_originals_hex"]))
        enrolled_old = [from_enrollment(entry) for entry in source["old_roles"]]
        assert all((old[v.spelling].tracked, old[v.spelling].causes) == (v.tracked, v.causes)
                   for v in enrolled_old) and len(enrolled_old) == len(old)
        new = sorted(map(from_enrollment, source["new_roles"]), key=lambda r: r.spelling)
        out["enrollment_sha256"] = sha256(args.new_roles.read_bytes()).hexdigest()
        assert len({x.spelling for x in new})==len(new)
        assert all(r.spelling not in old and len(r.causes)==8 for r in new)
        def pairs():
            yield from product(paid,new)
            yield from product(sorted((r for r in old.values() if not r.paid),key=lambda r:r.spelling),new)
            yield from combinations(new,2)
        out["new_roles"]=len(new)
        out["new_eligible_prefix"]=certified_pairs(pairs(),rows,names,args.stop_after)
    args.output.write_text(json.dumps(out,indent=2)+"\n")


if __name__=="__main__":
    main()
