"""Check the unchanged B371 supplement at the sealed birth-22 source."""

import gzip
from hashlib import sha256
import json
from itertools import combinations
import sys

from audit374 import HERE, archive, audit, need, previous
from birth51 import DONORS, SOURCES
from issued374 import TICKET, m_record


PLAN = "d49d1b40de5c57752e5c99976cf9e9418b9b874c"
LOCK = HERE / "revised_source_only.json.gz"


def source_only():
    """Use the lower layer and M prefix as the only experimental inputs."""
    declaration = f"research/{TICKET}/source_payment/plan.md"
    plan = previous.git_bytes(PLAN, declaration)
    base, formed, chosen, refs = m_record(DONORS, SOURCES, 1)
    old, j, source = archive.assemble(base, formed, chosen)
    births, draws = audit.archived_payers(formed)
    m, d = source["m"], source["d"]
    need(formed["terminal_birth"] == 22 and births[-1] == m, "The source-only input goes beyond the fixed M prefix")
    provenance = {"plan_seal": PLAN, "plan_path": declaration, "plan_sha256": sha256(plan).hexdigest(), "refs": refs}
    physical_d_prefix = old["omit_starting"].bare
    pair_donors = {pair: [law for law in physical_d_prefix if set(pair) <= set(law)] for pair in combinations(d, 2)}
    missing = [p for p, laws in pair_donors.items() if not laws]
    result = {**provenance, "M_age": len(births), "Q": source["q"], "D": d, "missing_D_pairs": missing,
              "D_pair_donors": [{"pair": p, "donors": laws} for p, laws in pair_donors.items()]}
    if len(missing) != 1:
        return result | {"status": "requires_exactly_one_missing_D_pair", "trials": []}
    pair, = missing
    need(pair not in audit.held(old["omit_starting"].paid) and all(pair in audit.held(old[a].paid) for a in ("actual", "omit_M")),
         "The original paid stages disagree with the literal missing lower pair")
    choice, trials = audit.repair_pair(old, pair, set(m) | set(d) | set(source["q"]))
    if choice is None:
        return result | {"status": "source_supplements_exhausted", "trials": trials}
    ordinary = audit.read_baseline(base, births, draws, source["q"], formed["decision"]["source"]["starting_index"])
    revised = audit.baseline_arms(ordinary, (choice,))
    need(all(pair in audit.held(arm.paid) and arm.bare == old[name].bare for name, arm in revised.items()),
         "The source supplement changes a real law or fails to supply the old pair")
    return result | {"status": "source_paid", "selection": choice, "trials": trials,
                     "source_projections": audit.check_source_tables(revised | {"omit_J": j}, source["q"], source["forbidden"]),
                     "revised_stage_digests": {name: previous.stamp(arm.paid) for name, arm in revised.items()}}


if __name__ == "__main__":
    if sys.argv[1:] != ["source"]:
        raise SystemExit("Use revised374.py source for the fixed birth-22 source check.")
    result = source_only()
    with LOCK.open("xb") as stream:
        stream.write(gzip.compress(previous.encode(result), mtime=0))
    print(json.dumps({"status": result["status"], "missing": result["missing_D_pairs"], "trials": len(result["trials"])}))
