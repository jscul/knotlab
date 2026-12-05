"""The frozen B373 group-6 parent and its marked intermediate reading."""

from functools import cache
from json import JSONDecoder
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for predecessor in ("DIRECT-DEEP-REUSE-20261205-001", "PAID-AND-DEEP-REUSE-20261205-001", "PAIRED-SOURCE-GROWTH-20261205-001"):
    sys.path.append(str(ROOT / "research" / predecessor / "independent"))

from actual_comparison import paid_introduction
from chronology370 import names, replay
from direct_inputs import all_historical, donor_group, path as prior_path
from paid370 import PaidSourceAudit, aliases, choose, gate, renamed
from paired_reader import earliest_repeat
from relations370 import digest, git_bytes, mask, read_at, require, stages


GROUP = 6
MARK = 99
HOLDER = 45
Q = (0, 1, 6, 10)
Q_EXCLUDED = ("0101", "1010")
R = (0, 1, 45, 10)
R_EXCLUDED = ("0111", "1000")
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = mask(ORIGINALS)
DONORS = "e7901c38b6db53d7c8e4b4181c33341c5aa3dd1b"
SOURCES = "ffce4f21f5d5a473a8d9edc598561c3afd1c6fc2"
OUTCOME = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
PAID_ANCESTOR = "1892d54410f291b4dda81eb3b2bc5326ce3a0267"
PAID_ARCHIVE = "research/DIRECT-DEEP-REUSE-20261205-001/independent_payments/paired_source_replay.json.gz"


def array_prefix(blob, key, count):
    """Decode only the nominated prefix of an ordered archive array."""
    marker = f'"{key}":['
    start = blob.index(marker) + len(marker)
    decoder = JSONDecoder()
    values = []
    while len(values) < count:
        value, end = decoder.raw_decode(blob, start)
        values.append(value)
        if len(values) < count:
            require(blob[end] == ",", "The archived array ends before the declared prefix")
        start = end + 1
    return values


@cache
def parent():
    old = git_bytes(OUTCOME, prior_path("later", GROUP)).decode("ascii")
    donor = read_at(DONORS, prior_path("donors", GROUP))
    enrolled = read_at(SOURCES, prior_path("enrollment", GROUP))
    history, references = all_historical()
    lower, provenance = donor_group(donor, GROUP, history, references)
    require(lower and len(lower) == 30 and donor["seed"] == 202612051373048 and donor["seed_count"] == 1,
            "The marked parent does not use its first genuinely independent seventh donor")
    births = tuple(map(tuple, array_prefix(old, "births", MARK)))
    native = array_prefix(old, "accepted_events", MARK)
    draws = native[-1]["raw_draw"]
    raw = array_prefix(old, "raw", draws)
    refused = array_prefix(old, "refusals", sum(row[5] == "rejected" for row in raw))
    checks = replay(lower, births, raw, refused, 202612052373006, 0.9)
    payer = tuple(tuple(r["held_pair"]) for r in native)
    post = lower + births
    require(native[-1]["stage_sha256"] == digest(post) == checks["terminal_roster_sha256"] and draws == 275
            and births[-1] == (11, 42, 45) and payer[-1] == (42, 45) and len(names(post)) == 58
            and native[-1]["payer_roster_indices"] == [99], "Actual order, seed, gate, holder clock or source pair at b99 differs")
    spec = enrolled["decision"]["source"]
    founder = enrolled["decision"]["founder"]
    source = {"birth": spec["source_birth"], "law": tuple(spec["source_knot"]), "axes": tuple(spec["quartet"]), "forbidden": tuple(spec["old_excluded"]),
              "lower_index": spec["starting_index"], "lower_law": tuple(spec["starting_knot"]),
              "prior_introduction": {"birth": founder["founder_birth"], "holder": founder["grown_name"], "erased": tuple(founder["founder_knot"])}}
    require(source["birth"] == 18 and source["axes"] == Q and source["forbidden"] == Q_EXCLUDED and source["lower_index"] == 4
            and source["prior_introduction"]["birth"] == 13 and tuple(map(tuple, enrolled["births"])) == births[:18],
            "The ancestral cut identities or enrolled actual source differ")
    repeated, narrow = earliest_repeat(lower, births[:22], source)
    require(repeated["birth"] == 22 and repeated["knot"] == (6, 13, 21), "The earlier Q signs do not reclose at the fixed source-only K")
    marked = stages(post[:-1], post[-1], R)
    require(len(marked["before"]) == 16 and len(marked["after"]) == 14 and tuple(marked["newly_lost"]) == R_EXCLUDED
            and all(marked["after_shape"].values()), "The known b99 reading is not the declared ordered intermediate knot")
    return {"base": lower, "births": births, "payers": payer, "physical_seed": 202612052373006, "raw_draw_count": draws,
            "physical_roster_sha256": digest(post), "native_trace": checks, "lower_provenance": provenance,
            "source": source, "repeat": repeated, "all_before_K_source_reads": narrow, "marked_relation": marked,
            "source_paid_selection": enrolled["decision"]["baseline"]}


@cache
def init_paths():
    fixed = parent()
    base, b, pay = fixed["base"], fixed["births"], fixed["payers"]
    source = fixed["source"]
    width = max(names(base + b[:17])) + 1
    archived = read_at(PAID_ANCESTOR, PAID_ARCHIVE)
    archive_reader = PaidSourceAudit(base, b[:18], pay[:18])
    baseline = archive_reader.first_paid(Q, source["lower_index"])
    chosen = baseline["selected"]
    require(baseline["passes"] and list(chosen["private_names"]) == list(range(width, width + 3))
            and all(chosen[k] == fixed["source_paid_selection"][k] for k in ("t", "h", "c")),
            "The independent lawful M/D setup chooses a different first private comparison")
    reference = {"keep_M_K": "actual", "omit_M": "omit_M", "omit_K": "actual", "omit_M_K": "omit_M", "omit_D": "omit_starting"}
    rosters = {label: baseline["paid_rosters"][native] for label, native in reference.items()}
    skip = {"omit_K", "omit_M_K"}
    steps = {label: [] for label in rosters}
    for age, (proposal, actual) in enumerate(zip(b[18:], pay[18:], strict=True), 19):
        next_law, drawn = renamed(proposal, width), renamed(actual, width)
        fixed_draws = {}
        for label in ("keep_M_K", "omit_M", "omit_D"):
            stage = rosters[label]
            possible = aliases(stage, next_law, max(names(stage)) + 1)
            fixed_draws[label] = choose(possible, drawn)
        for label in rosters:
            if age == 22 and label in skip:
                continue
            original = "keep_M_K" if label == "omit_K" else "omit_M" if label == "omit_M_K" else label
            before = rosters[label]
            possible = aliases(before, next_law, max(names(before)) + 1)
            best = fixed_draws[original]
            require(best in possible, "The fixed ancestor payment is missing in its retained or K-skipped history")
            rosters[label] += (next_law,)
            verdict = gate(rosters[label])
            require(verdict["passes"], "One previously lawful older reference fails independently")
            steps[label].append({"birth": age, "real_law": proposal, "new_payer": best, "uses_drawn": drawn == best})
    j = paid_introduction(base, b, pay, source["prior_introduction"]["birth"])
    require(j["passes"], "The exact B373 introducing-history counterfactual fails before the fixed mark")
    rosters["omit_J"] = j["paid_roster"]
    steps["omit_J"] = j["steps"]
    for label, stage in rosters.items():
        rows = archived["chronologies"][label]
        if "terminal_stage_sha256" in rows:
            require(digest(stage) == rows["terminal_stage_sha256"], "A paid b99 chronological roster hash differs from the independent published control")
        require(rows["first_failure"] is None and archived["actual_pair_held_and_used"][label], "An older history is not independently verified through b99")
        chosen_pair = tuple(v + (v >= j["founder"]) for v in pay[-1]) if label == "omit_J" else renamed(pay[-1], width)
        require(set(chosen_pair) < set(stage[-1]) and any(set(chosen_pair) < set(k) for k in stage[:-1]),
                "One of the six known b99 paid comparisons cannot use the actual payer")
    return {"rosters": rosters, "paid_steps": steps, "M_D_mapping_boundary": width, "M_D_companion": chosen["c"], "M_D_held_peer": chosen["h"],
            "M_D_focus": chosen["t"], "prior_lower_payments": archive_reader.lower_history(source["lower_index"])[1]["old_draws"],
            "J_mapping_boundary": j["founder"], "J_smaller_drawn_endpoint": j["smaller"], "known_result_seal": PAID_ANCESTOR,
            "known_paid_endpoint": archived["endpoint"]}
