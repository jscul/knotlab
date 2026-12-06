"""Resolve immutable physical history inputs shared by the two four-grown studies."""

from hashlib import sha256
import gzip
import json
from pathlib import Path
from subprocess import check_output, run

from grown_census import history


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EPIC = "GROWN-RECURSION-20261205-001"
N = f"artifacts/{EPIC}N/{EPIC}N-E001_strict"
Q = f"artifacts/{EPIC}Q/{EPIC}Q-E001_weighting"
N_SEAL = "1b50a4bae295536cea01290699c7a4bde2aaefbd"
Q_DESIGN = "7bde57fc1635612132439367f28f36f0ecd0d1e0"
Q_LOWER = "6b95f14a5cb0f56db8aac657922b59f1aa87fc54"
R_DESIGN = "69906e893eda559ff389b64eef35476759005a04"
S_DESIGN = "65e15a6fdd4d65b056d4b7e3902b7539bd09fa24"
ARMS = ("uniform", "newest_pair")


def require(check, message):
    if not check:
        raise ValueError(message)


def digest(data):
    return sha256(json.dumps(data, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")).hexdigest()


def at(revision, path):
    raw = check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw), {"revision": revision, "path": path, "sha256": sha256(raw).hexdigest()}


def ancestry(*seals):
    for previous, later in zip(seals, seals[1:]):
        run(["git", "merge-base", "--is-ancestor", previous, later], cwd=ROOT, check=True)


def remember(here, name, evidence, timing):
    path = here / name
    raw = json.dumps({"evidence": evidence, "timing": timing}, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii") + b"\n"
    if path.exists():
        require(json.loads(gzip.decompress(path.read_bytes()))["evidence"] == json.loads(raw)["evidence"],
                "The reproducible result differs from an existing receipt")
    else:
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(gzip.compress(raw, mtime=0))
        tmp.replace(path)
    return {"path": str(path), "sha256": sha256(path.read_bytes()).hexdigest()}


def verify_receiving_as_recorded(base, events, source):
    age = source["birth"]
    stage, _ = history(base, events[:age], digest)
    config = source["configuration"]
    mark = source["marker"]
    event = events[age - 1]
    require(age == config["birth"] == mark["birth"] and config["D"] == base[config["D_index"]]
            and mark["axes"] == config["R"] and mark["words"] == config["R_words"]
            and event["knot"] == mark["knot"] == config["N"] and event["held_pair"] == mark["payer"] == config["N_payer"]
            and tuple(map(tuple, source["stage"])) == stage and digest(stage) == source["source_stage_sha256"]
            and source["cuts"]["bare_R"] == [len(stage) - 1] and source["cuts"]["omit_D"] == [config["D_index"]],
            "The actual earlier mark, ordered real roster, or designated lower omission differs")


def verify_raw(tape, events, *, absolute, offset=0):
    raw = tape["raw"]
    require(tape["raw_sha256"] == digest(raw) and len(events) == len(tape["births"]), "A sealed physical ledger does not bind its captured rows")
    accepted = [row for row in raw if row[5] == "accepted"]
    for row, event, law in zip(accepted, events, tape["births"], strict=True):
        draw, birth, pair, third, knot = row[:5]
        require(draw == event["raw_draw"] and (birth + offset if absolute else birth) == event["birth"]
                and pair == event["held_pair"] and third == event["third"] and knot == event["knot"] == law,
                "A census attaches a loss to a different raw spelling or chronology")


def n_tape(replicate):
    require(replicate in range(1, 8), "The selected closed N fixture does not exist")
    binding, b = at(N_SEAL, f"{N}/binding.json")
    ref = binding["source"]["sealed_L_source"]
    record, o = at(ref["seal"], ref["path"])
    origin = record["origin"]
    require(o["sha256"] == ref["sha256"], "The archived N source is not the issued earlier mark")
    directory = f"{N}/suffixes/rep-{replicate}"
    tape, t = at(N_SEAL, f"{directory}/physical.json.gz")
    stop, s = at(N_SEAL, f"{directory}/stop.json")
    base, initial = origin["base"], origin["events"]
    post = tape["absolute_accepted_events"]
    all_events = initial + post
    verify_receiving_as_recorded(base, all_events, origin)
    verify_raw(tape, post, absolute=True, offset=len(initial))
    stage, _ = history(base, all_events, digest)
    require(stop["evidence_sha256"]["physical.json.gz"] == t["sha256"] and stop["start"] == origin["birth"] == len(initial)
            and stop["end"] == len(all_events) and stop["end_stage_sha256"] == tape["stage_sha256"] == digest(stage),
            "The examined archive extends its sealed raw end or changes the source")
    return base, all_events, origin, {"binding": b, "source": o, "tape": t, "stop": s}


def q_tape(release, group, arm, *, need_receiving=True):
    require(group in range(8) and arm in ARMS, "The requested analysis opens another Q stream")
    ancestry(Q_DESIGN, Q_LOWER, release)
    where = f"{Q}/streams/group-{group}/{arm}"
    stop, s = at(release, f"{where}/stop.json")
    donor, d = at(Q_LOWER, f"{Q}/donors/group-{group}.json")
    require(stop["lower_donor_seal"] == Q_LOWER and digest(donor) == stop["donor_sha256"]
            and stop["group"] == donor["group"] == group and stop["arm"] == arm,
            "The stopped Q stream changes its actual earlier donor or arm")
    refs = {"donor": d, "stop": s}
    base, events, origin = donor["base"], [], None
    if base is None:
        require(stop["stop"]["status"] == "spent_lower_group" and stop["raw_offers"] == stop["accepted_births"] == 0,
                "A spent lower donor has Q upper events")
        return base, events, origin, stop, refs
    terminal = next((x for x in ("use", "R", "M") if stop["phases"][x]["raw_offers"]), None)
    require(terminal is not None, "An enrolled lower has no tried upper history")
    tape, t = at(release, f"{where}/{terminal}.json")
    refs["tape"] = t
    events = tape["accepted_events"]
    verify_raw(tape, events, absolute=False)
    stage, _ = history(base, events, digest)
    require(len(events) == tape["terminal_birth"] == stop["accepted_births"] == stop["stop"]["birth"] and len(tape["raw"]) == stop["raw_offers"]
            and digest(stage) == tape["stage_sha256"] == stop["stage_sha256"] and tape["authority"] == stop["authority"],
            "Q's physical start, roster, stopped accepted ages or total raw clock differ")
    if need_receiving and stop["marks"]["R"]:
        pointer = stop["phases"]["R"]["receiving_source"]
        origin, r = at(release, pointer["path"])
        require(pointer["file_sha256"] == r["sha256"] and origin["birth"] == stop["marks"]["R"]["birth"],
                "A new four-grown census starts on a different higher mark")
        verify_receiving_as_recorded(base, events, origin)
        refs["R"] = r
    return base, events, origin, stop, refs
