"""Transport two signed native rosters across their last, independent three-name knot."""

import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

from grow_lowers import checker
from screen_supply import digest, require, write_output


ROOT = Path(__file__).resolve().parents[3]
EPIC = "GROWN-LOWER-SUPPLY-20261206-001"
VERIFIER = ROOT / "proofs" / (EPIC+"H") / (EPIC+"H-P001_eight_original_causes") / "check.py"
spec = importlib.util.spec_from_file_location("signed_lower_proof", VERIFIER)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


def transport(row, mapping, new_id):
    def pins(old):
        return [[mapping[v], b] for v, b in old]

    def states(old):
        return [hex(sum(((int(w,16) >> src) & 1) << dst for src,dst in mapping.items())) for w in old]

    parents = []
    for parent in row["parents"]:
        leaves = []
        for leaf in parent["first_joins"]:
            feeds = [{**f, "measured": mapping[f["measured"]], "hidden": mapping[f["hidden"]]} for f in leaf["feeds"]]
            leaves.append({**leaf, "public": [mapping[v] for v in leaf["public"]], "feeds": feeds})
        dropped = parent["replaced_original"]
        parents.append({**parent, "original_pins":pins(parent["original_pins"]),
                        "old_original_pins":pins(parent["old_original_pins"]),
                        "replaced_original":mapping[dropped] if dropped is not None else None, "first_joins":leaves,
                        "earlier_original_footprint":[mapping[v] for v in parent["earlier_original_footprint"]]})
    return {"rank":row["rank"], "case_id":new_id, "from_case":row["case_id"],
            "family":row["family"], "parents":parents, "shared_public":pins([row["shared_public"]])[0],
            "relative_sign":row["relative_sign"], "signed_original_pins":pins(row["signed_original_pins"]),
            "complete_originals_hex":states(row["complete_originals_hex"]),
            "cut_originals_hex":[{"lower_index":r["lower_index"], "states_hex":states(r["states_hex"])}
                                 for r in row["cut_originals_hex"]]}


def compare(path):
    before = json.loads(gzip.decompress(path.read_bytes()))
    old_binding = before["source_receipt"]
    growth_path = Path(old_binding["path"])
    require(hashlib.sha256(growth_path.read_bytes()).hexdigest()==old_binding["sha256"], "changed growth data")
    growth = json.loads(growth_path.read_bytes())
    raw = growth["all_retained_raw_knots"][:old_binding["birth_count"]]
    physical_names = old_binding["physical_name_for_original_index"]
    require(raw == [[physical_names[v] for v in row] for row in before["base"]], "changed chronological roster")
    retained = sorted({v for knot in raw[:-1] for v in knot})
    require(len(retained)==36 and len(physical_names)==39 and set(retained).isdisjoint(raw[-1]), "not a single new component")
    require(checker.gate(list(map(tuple,raw[:-1])),27)["faithful"], "preceding native roster failed its gate")
    index = {name:i for i,name in enumerate(retained)}
    mapping = {i:index[v] for i,v in enumerate(physical_names) if v in index}
    lower = [[index[v] for v in knot] for knot in raw[:-1]]
    root_id = f"stream-{growth['stream']}-36-before-isolated"
    cases = [transport(row,mapping,f"{root_id}-{i}") for i,row in enumerate(before["passing_candidates"],1)]
    verified = [check.check_roles(row, lower, len(retained)) for row in cases]
    binding = {**old_binding, "target":"preceding isolated 39th-name birth", "birth_count":len(lower),
               "physical_name_for_original_index":retained,"physical_roster_sha256":digest(raw[:-1]),
               "prospective_supplement":"3bbd78cae1"}
    return {"schema_version":1,"n":len(retained),"base":lower,"base_sha256":digest(lower),"roster_id":root_id,
            "source_receipt":binding,"passing_candidates":cases,"counts":{"signed_passes_saved":len(cases)},
            "raw_independent_original_knot":raw[-1],"full_extensions_per_earlier_original":6,
            "later_physical_certificate":str(path),"later_physical_certificate_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
            "signed_verification_on_predecessor":verified}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("certificate",type=Path)
    p.add_argument("output",type=Path)
    args = p.parse_args()
    result = compare(args.certificate)
    print(result["roster_id"], len(result["base"]), result["raw_independent_original_knot"],
          len(result["passing_candidates"]), write_output(args.output,result))
