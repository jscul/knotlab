"""Previous independent whole-stage checker applied to this single fixed receipt."""

from hashlib import sha256
from time import process_time
import gzip
import json

from replay import HERE, PACK, FORMATION
from proof_paid_stages import Audit, moves


if __name__ == "__main__":
    started = process_time()
    document = json.loads(gzip.decompress(PACK.read_bytes()))
    formation = json.loads(FORMATION.read_bytes())
    snapshot, = [s for s in formation["snapshots"] if "thinned" in s["target_sizes"]]
    base = tuple(map(tuple, snapshot["roster"]))
    winner = document["results"][0]["top"]["winner"]
    audit = Audit()
    audit.paid(winner["paid"], base, moves(winner["proposal"]["tape"]), "top")
    for i, p in enumerate(winner["both_paid_parents"]):
        audit.paid(p["paid"], base, moves(p["physical_parent"]["moves"]), f"parent_{i+1}")
    result = {"seal": "edd8fecd9a", "receipt_sha256":sha256(PACK.read_bytes()).hexdigest(),
              "counts":dict(audit.counts),"cpu_seconds":round(process_time()-started,3)}
    (HERE / "native_arms.json").write_text(json.dumps(result,indent=2)+"\n")
    print("Certified all successful matched native comparisons", result["cpu_seconds"],flush=True)
