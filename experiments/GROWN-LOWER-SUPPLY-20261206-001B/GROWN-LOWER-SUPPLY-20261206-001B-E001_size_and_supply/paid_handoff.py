"""Give the paid study a unique traversal rank for each released physical case."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("signed", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    source = args.signed.read_bytes()
    doc = json.loads(gzip.decompress(source))
    cases = doc["passing_candidates"]
    ordered = sorted(cases, key=lambda c:(("CC","AC","AA").index(c["family"]), c["rank"], c["case_id"]))
    new = []
    for number, case in enumerate(ordered, 1):
        new.append({**case, "rank":number, "within_supplement_rank":case["rank"]})
    if len({c["case_id"] for c in new}) != len(new):
        raise ValueError("Duplicate physical case identifier")
    out = {key:doc[key] for key in ("schema_version","roster_id","n","base","base_sha256","source_receipt")}
    out.update(passing_candidates=new, counts={"signed_passes_saved":len(new)},
               physical_source=str(args.signed), physical_source_sha256=hashlib.sha256(source).hexdigest(),
               upstream_outcomes=doc.get("outcomes",doc.get("counts")), order="C/C then C/A then A/A, preserving the source visit rank inside each family")
    payload = gzip.compress((json.dumps(out,separators=(",",":"))+"\n").encode(),mtime=0)
    with args.output.open("xb") as f:
        f.write(payload)
    print(args.output, hashlib.sha256(payload).hexdigest(), len(new))


if __name__ == "__main__":
    main()
