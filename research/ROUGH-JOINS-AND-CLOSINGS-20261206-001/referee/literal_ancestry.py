"""Count the literal old cuts and paying pairs directly on every matched rough prefix."""

from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCH = next((ROOT / "artifacts/SIXTEEN-CAUSES-20261206-001A").glob("*E001*"))
D = HERE.parents[1] / "ROUGH-JOINS-AND-CLOSINGS-20261206-001D"
TAPES = HERE.parents[1] / "ROUGH-WEAVE-20261206-001A/samples"


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def run():
    manifest = json.loads((ARCH / "audit.json").read_bytes())
    candidates = {}
    for name in ("enrollment", "scan"):
        path = ARCH / (name + ".json.gz")
        assert sha256(path.read_bytes()).hexdigest() == manifest[name + "_sha256"]
    rosters = read(ARCH / "enrollment.json.gz")
    dense = list(map(tuple, rosters["base"]))
    assert rosters["source"]["physical_name_for_original_index"] == [v for v in range(81) if v != 18]
    for row in [*rosters["old_roles"], *rosters["new_roles"]]:
        proof = row["proof"]
        cuts, public, payers = [], [], []
        for parent in proof["parents"]:
            for first in parent["first_joins"]:
                public.append(tuple(sorted(first["public"])))
                for feed in first["feeds"]:
                    cuts.append(dense[feed["lower_index"]])
                    payers.append(tuple(sorted((feed["hidden"],feed["measured"]))))
        assert len(set(cuts)) == 8 and len(public) == 4 and len(payers) == 8
        candidates[tuple(proof["physical_variant_indices"])] = (cuts, public, payers)
    assert len(candidates) == 2401
    scan = read(ARCH / "scan.json.gz")
    pairs = [(tuple(a),tuple(b)) for _,_,a,b,*_ in scan["eligible_pairs"]]
    assert len(pairs) == 53529 and len(scan["original_projections"]) == 52095
    outcome = []
    for i in range(16):
        reported = read(D / "literal" / f"tape_{i:02d}.json.gz")
        tape = read(TAPES / f"seed_{i:02d}.json.gz")
        position = 1 + next(k for k,row in enumerate(tape["knots"]) if 79 in row)
        assert position == reported["row_prefix_length"]
        rough = {tuple(t) for t in tape["knots"][:position]}
        held = {p for t in rough for p in combinations(t,2)}
        values = {key:(sum(t in rough for t in cuts),sum(p in held for p in public),sum(p in held for p in pay))
                  for key,(cuts,public,pay) in candidates.items()}
        assert all(c < 8 for c,_,_ in values.values())
        totals = [Counter() for _ in range(3)]
        for a, b in pairs:
            for j in range(3):
                totals[j][values[a][j]+values[b][j]] += 1
        for hist,field in zip(totals,("literal_source_cut_count_histogram","public_occurrences_held_of_eight",
                                      "feeder_pair_occurrences_held_of_sixteen"),strict=True):
            assert {str(k):v for k,v in hist.items()} == reported[field]
        assert not reported["physical_cut_and_pair_present_counts"]
        outcome.append({"tape": i,"knots": position, "most_of_eight_original_terms_on_one_role": max(q[0] for q in values.values()),
                        "most_of_sixteen_original_terms_on_one_pair": max(totals[0]),
                        "actual_full_original_ancestries": totals[0][16]})
    return {"dense_original_knots":len(dense),"archived_parent_roles":len(candidates),
            "frozen_pairs":len(pairs),"all_physical_pair_readings":16*len(pairs),"tapes":outcome}


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
