"""Settle already-frozen A/A cases by necessary conditions ahead of paid replay."""

from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from zero_step_job import OUT, PLAN, ROOT, input_certificate, load_case, whole_family_refusal, write_output
from zero_step_joint_pins import one_side


def maybe_read(path):
    if not path.exists():
        return {}
    try:
        return json.loads(gzip.decompress(path.read_bytes()))
    except (EOFError, ValueError):
        return {}


def already_decided(folder, ordinal):
    name = folder / f"zero_step_{ordinal:02d}.json.gz"
    if maybe_read(name).get("all_registered_spellings_settled"):
        return True
    return any(maybe_read(folder / f"zero_step_{ordinal:02d}_{kind}.json.gz").get("exact_family_refusal")
               for kind in ("necessary", "joint_pins", "preflight"))


def prove(row, plan_sha):
    began = perf_counter()
    doc, source = input_certificate(ROOT / row["path"], row["sha256"])
    base = tuple(map(tuple, doc["base"]))
    parents, measured, _ = load_case(doc["passing_candidates"][0], doc["n"], base)
    static = whole_family_refusal(base, parents, measured)
    sweeps = []
    if static is None:
        for side, parent in enumerate(parents):
            proof = one_side(doc["n"], base, parent, measured, side)
            sweeps.append(proof)
            if proof["exact_impossibility_for_this_side"]:
                break
    return {"ordinal": row["ordinal"], "case_id": row["case_id"], "docket_sha256": plan_sha, "source": source,
            "exact_family_refusal": bool(static) or any(p["exact_impossibility_for_this_side"] for p in sweeps),
            "older_projection_or_original_payer_refusal": static, "joint_original_context_sweeps": sweeps,
            "actual_paid_offers_opened": 0, "seconds": perf_counter()-began}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--from-ordinal", type=int, default=4)
    args = cli.parse_args()
    manifest = PLAN.read_bytes()
    plan = json.loads(manifest)
    digest = sha256(manifest).hexdigest()
    for row in plan["cases"]:
        ordinal = row["ordinal"]
        if ordinal < args.from_ordinal or row["family"] != "AA" or already_decided(OUT, ordinal):
            continue
        if any(maybe_read(p).get("baseline", {}).get("outcome") == "paid_top" for p in OUT.glob("zero_step_??.json.gz")):
            break
        path = OUT / f"zero_step_{ordinal:02d}_preflight.json.gz"
        if path.exists():
            continue
        result = prove(row, digest)
        print(json.dumps({"ordinal": ordinal, "exact": result["exact_family_refusal"], "seconds": result["seconds"],
                          "sha256": write_output(path, result)}), flush=True)


if __name__ == "__main__":
    main()
