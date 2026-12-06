"""Audit 28 transport on specified released streams up to their first K or its cap."""

import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

from flip import HERE, M, Q_WORDS, ROLE, WHOLE_ID, helpers, origin, record, require, trajectory


TICKET = "FREE-FROM-BIRTH-24-20261205-001"
FAMILY = Path("artifacts") / TICKET / (TICKET + "-E001_free") / "streams"


def stream(s, base, prefix, release, group, refs):
    path = FAMILY / f"stream-{group}"
    stop = record(release, path / "stop.json", refs)
    raw = record(release, path / "K.json", refs)
    require(stop["seed"] == raw["seed"] == 202612052383000 + group and stop["stream"] == group
            and raw["whole_source_stage"] == WHOLE_ID, "different source or branch seed")
    new = tuple(map(tuple, raw["births"]))
    events = raw["accepted_events"]
    require(0 < len(new) <= 64 and len(new) == len(events) and stop["end"] >= events[-1]["absolute_birth"],
            "wrong or unclosed K search window")
    require(all(tuple(e["knot"]) == new[i] and e["absolute_birth"] == M + i + 1
                and e["stage_sha256"] == s.digest(base + prefix + new[:i + 1]) for i, e in enumerate(events)),
            "accepted event or physical stage SHA mismatch")
    decision = raw["decision"]
    if decision:
        require(decision == stop["marks"]["K"] and decision["birth"] == 24 + len(new)
                and tuple(decision["knot"]) == new[-1], "first K does not end this phase")
    else:
        require(stop["stop"] == "no_K" and len(new) == 64, "incomplete K cap")
    result = trajectory(s, base, prefix, new)
    lo = Q_WORDS[0]
    k = decision["birth"] if decision else None
    require(result["first"].get("omit_M_lost_Q") == k, "independent literal Q disappearance differs from selected K")
    end = result["stages"][-1]
    pre = result["stages"][-2]
    counts = {arm: [len(x["signed"][lo][arm]["originals"]) for x in (pre, end)] for arm in ROLE}
    first = result["first"]
    return {"group": group, "stop": stop["stop"], "K": k, "end_of_repeat_search": end["birth"], "K_knot": new[-1] if k else None,
            "first_raw_28_incidence": first.get("accepted_28_incidence"), "first": first,
            "before_end_and_at_end_original_counts_per_sign": counts,
            "survivor_flip_failure_positions": sorted(result["survivor_routes"][lo]["J_survivors_by_first_violated_law_on_their_flip"]),
            "full_state_profiles": result}


def dump(result, tag):
    encoded = gzip.compress((json.dumps(result, separators=(",", ":"), sort_keys=True) + "\n").encode(), compresslevel=9, mtime=0)
    if tag:
        path = HERE / (tag + ".json.gz")
        if path.exists():
            require(path.read_bytes() == encoded, "saved profile differs")
        else:
            path.write_bytes(encoded)
    for row in result["profiles"]:
        print(row["group"], "K", row["K"], "counts", row["before_end_and_at_end_original_counts_per_sign"],
              "first", row["first"], "surviving separation positions", row["survivor_flip_failure_positions"])
    print(sha256(encoded).hexdigest())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--revision", required=True)
    p.add_argument("--groups", nargs="+", required=True, type=int)
    p.add_argument("--receipt", help="save under this basename in the analysis directory")
    args = p.parse_args()
    require(len(args.revision) == 40 and all(b in "0123456789abcdef" for b in args.revision)
            and args.groups == sorted(set(args.groups)) and set(args.groups) <= set(range(8)), "unrecognized inputs")
    require(not args.receipt or args.receipt.isidentifier(), "illegal receipt name")
    refs = {}
    h = helpers(refs)
    lo, initial = origin(h, refs)
    profiles = [stream(h, lo, initial, args.revision, i, refs) for i in args.groups]
    dump({"release": args.revision, "references": refs, "profiles": profiles}, args.receipt)
