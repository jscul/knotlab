"""Check the same word separately on each parent, jointly, and on their sixteen knots."""
import argparse
from dataclasses import dataclass
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Minisat22

ROOT = Path(__file__).resolve().parents[3]
STUDY = "LAST-TWENTY-TWO-20261206-001"
SOURCE = "SIXTEEN-CAUSES-20261206-001A"
PREVIOUS = "ALTERNATE-THINNINGS-20261206-001A"
project = next((ROOT / "experiments" / PREVIOUS).glob("*-E001_*"))
sys.path.insert(0, str(project))
from project import Projection

def read(path):
    with gzip.open(path, "rt") as stream:
        return json.load(stream)

def constraints(rows):
    return [tuple(sign * (name + 1) for name in row) for row in rows for sign in (-1, 1)]

@dataclass(frozen=True)
class Parent:
    measured: frozenset
    hidden: frozenset
    cuts: tuple

def parents(source):
    bank = {}
    for entry in source["old_roles"] + source["new_roles"]:
        proof = entry["proof"]
        identity = tuple(proof["physical_variant_indices"])
        slots = [slot for parent in proof["parents"] for join in parent["first_joins"] for slot in join["feeds"]]
        cuts = tuple(slot["lower_index"] for slot in slots)
        assert identity not in bank and len(set(cuts)) == 8
        assert set(cuts) == {cut["lower_index"] for cut in proof["cut_originals_hex"]}
        bank[identity] = Parent(frozenset(x for x, _ in proof["signed_original_pins"]),
                                frozenset(slot["hidden"] for slot in slots), cuts)
    return bank

def by_hit(pairs, bank):
    bins = {False: [], True: []}
    for pair in pairs:
        rank, _, left_id, right_id, shared, _ = pair[:6]
        left, right = (bank[tuple(k)] for k in (left_id, right_id))
        assert left.measured & right.measured == {shared}
        hit = bool(left.hidden & right.measured or right.hidden & left.measured)
        key = sha256(f"{STUDY}|extra-knots|{rank}".encode()).digest()
        bins[hit].append((key, rank, pair))
    return {hit: sorted(values) for hit, values in bins.items()}

def model(solver, pinned, rows, n):
    assumptions = [(name + 1) * (2 * bit - 1) for name, bit in pinned.items()]
    if not solver.solve(assumptions=assumptions):
        return None
    ones = {lit - 1 for lit in solver.get_model() if 0 < lit <= n}
    assert all((name in ones) == value for name, value in pinned.items())
    assert all(len({name in ones for name in row}) == 2 for row in rows)
    return hex(sum(1 << name for name in ones))

def components_without_shared(rows, n, shared, left, right):
    representatives = list(range(n))
    def root(name):
        while representatives[name] != name:
            name = representatives[name]
        return name
    for row in rows:
        rest = [x for x in row if x != shared]
        for name in rest[1:]:
            representatives[root(name)] = root(rest[0])
    return not ({root(x) for x in left if x != shared} & {root(x) for x in right if x != shared})

def check(pair, bank, source, scan, project_rows, full_solver):
    rank, _, key_l, key_r, shared, entry = pair[:6]
    left, right = (bank[tuple(k)] for k in (key_l, key_r))
    panel = scan["original_projections"][entry]
    measured = set(panel["axes"])
    assert measured == left.measured | right.measured
    assert set(left.cuts).isdisjoint(right.cuts)
    cuts = sorted(left.cuts + right.cuts)
    pos = [k + 1 for k in cuts]
    diag = project_rows.diagnose(pos, sorted(measured))
    full16 = diag["status"] == "full_original_projection"
    assert full16 or diag["status"] == "missing_original_word"
    raw = source["base"]
    n = source["n"]
    rows16 = [raw[i] for i in cuts]
    # In the blocked-on-sixteen case take their own missing word. In the
    # open-on-sixteen case use the archive's missing word for this full lower.
    forbidden = panel["forbidden_pins"] if full16 else diag["forbidden_original_pins"]
    pins = dict(forbidden)
    assert set(pins) <= measured and panel["status"] == "missing"
    word = {name: pins.get(name, 0) for name in sorted(measured)}
    lifts = []
    with Minisat22(bootstrap_with=constraints(rows16)) as lower16:
        for flip in (0, 1):
            values = {name: value ^ flip for name, value in word.items()}
            separate = [model(full_solver, {x: values[x] for x in side.measured}, raw, n)
                        for side in (left, right)]
            assert all(x is not None for x in separate)
            assert model(full_solver, values, raw, n) is None
            smaller = model(lower16, values, rows16, n)
            assert (smaller is not None) == full16
            lifts.append(dict(left_on_full=separate[0], right_on_full=separate[1], joint_on_16=smaller))
    separated16 = components_without_shared(rows16, n, shared, left.measured, right.measured)
    assert not separated16 or full16
    return dict(rank=rank, role_keys=[key_l,key_r], shared=shared, left_measured=sorted(left.measured),
                right_measured=sorted(right.measured), active_row_positions=pos,
                private_measurements_separate_on_16=separated16,
                all_joint_words_on_16=full16, missing_pins=forbidden, word=word, signed_extensions=lifts,
                sixteen_proof=diag, full_roster_missing_word_receipt=entry)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    home = next((ROOT / "artifacts" / SOURCE).glob("*-E001_*"))
    paths = [home / "enrollment.json.gz", home / "scan.json.gz"]
    source, scan = map(read, paths)
    bank = parents(source)
    bins = by_hit(scan["eligible_pairs"], bank)
    sample_n = 1 if args.pilot else 256
    selected = [(hit, row) for hit, queue in bins.items() for _, _, row in queue[:sample_n]]
    project_rows = Projection(source["base"])
    results = []
    with Minisat22(bootstrap_with=constraints(source["base"])) as full_solver:
        for hit, pair in selected:
            results.append(dict(hit=hit, **check(pair, bank, source, scan, project_rows, full_solver)))
    summary = []
    for hit, frame in bins.items():
        rows = [r for r in results if r["hit"] == hit]
        summary.append(dict(hidden_hit=hit, frame=len(frame), sample=len(rows),
                            all_words_on_16=sum(r["all_joint_words_on_16"] for r in rows),
                            blocked_on_16=sum(not r["all_joint_words_on_16"] for r in rows),
                            separate_measurements_on_16=sum(r["private_measurements_separate_on_16"] for r in rows),
                            full_lower_separate_parent_lifts=2*2*len(rows),
                            full_lower_joint_failures=2*len(rows)))
    out = dict(inputs={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths},
               name_order_compact_to_original=source["source"]["physical_name_for_original_index"],
               note="Positive models use compact original-index bits. Row positions count from one on the terminal 165. The two sign records include the complement of the complete shared word.",
               selection="SHA-256 of LAST-TWENTY-TWO-20261206-001|extra-knots| and the archived decimal pair_rank",
               summary=summary, measured_seconds=round(perf_counter()-start,4), observations=results)
    file=Path(__file__).with_name("pilot.json" if args.pilot else "receipts.json.gz")
    if args.pilot:
        file.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    else:
        with gzip.GzipFile(str(file),"wb",mtime=0) as stream:
            stream.write((json.dumps(out,sort_keys=True,separators=(',',':'))+'\n').encode())
    print(json.dumps({k:out[k] for k in ["summary","measured_seconds"]}))

if __name__ == "__main__":
    main()
