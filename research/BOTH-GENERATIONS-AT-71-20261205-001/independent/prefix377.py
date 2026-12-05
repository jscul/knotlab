"""Rebuild the archived physical and paid prefixes through birth 71 only."""

from functools import cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = "REQUEST-AND-FURTHER-USE-20261205-001"
PRIOR_RESEARCH = ROOT / "research" / PRIOR
LIBRARY_SEAL = "f5058fcac16c0935697914ba9cb9d41496941794"
PARENT_TAPE = "1bf063ebf602413cba3251bb4f72175bc6d577b6"
REQUEST_PLAN = "1865be41f100416b3ee205ed5c7f5e4cf2a77a4f"
REQUEST_LOCK = "c2546362d29c8423c29a0393013d2d131738a925"
BRANCH_FILE = f"artifacts/{PRIOR}/{PRIOR}-E001_two_tests/physical/group-2.json"
PARENT_AGE, AGE, HOLDER = 51, 71, 46
R, R_EXCLUDED = (0, 3, 32, 15), ("0010", "1101")
Q, Q_EXCLUDED = (0, 3, 8, 15), ("0000", "1111")


for name in ("independent_request/request375.py", "independent_request/continuation376.py",
             "independent_request/later_replay.json.gz", "independent_further/fresh_control.py",
             "independent_further/further_reading.py"):
    path = PRIOR_RESEARCH / name
    saved = subprocess.check_output(["git", "show", f"{LIBRARY_SEAL}:{path.relative_to(ROOT)}"], cwd=ROOT)
    if path.read_bytes() != saved:
        raise ValueError(f"An independent archived input changed: {path}")


checkers = [str(PRIOR_RESEARCH / name) for name in ("independent_request", "independent_further")]
sys.path[:0] = checkers
try:
    from continuation376 import continue_actual, reached_ancestors
    from fresh_control import first_template
    from further_reading import exact_original_cohort
    from request375 import audit, exact, need, originals, previous, replay_branch
finally:
    del sys.path[:len(checkers)]


def accepted_array(raw, key, count):
    """Decode only the requested entries of one compact archive array."""
    where = raw.index(f'"{key}":[') + len(key) + 4
    decoder = json.JSONDecoder().raw_decode
    entries = []
    for i in range(count):
        if i:
            need(raw[where] == ",", f"Missing prefix entries for {key}")
            where += 1
        entry, where = decoder(raw, where)
        entries.append(entry)
    return entries


def registered_offers(physical, holder):
    names = set(exact.names(physical))
    written = set(physical)
    need(holder in names, "The tested holder must have already grown at this prefix")
    # Treat a native draw as a held pair and an existing, different third name.
    held = audit.held(physical)
    ordered = set()
    for pair in held:
        for third in (names - set(pair)) if holder in pair else (holder,):
            law = tuple(sorted((*pair, third)))
            if len(set(law)) == 3 and law not in written:
                ordered.add((law, pair))
    return tuple(sorted(ordered))


@cache
def known_prefix():
    plan_file = f"research/{PRIOR}/preregistration.md"
    origin, original_ancestry = reached_ancestors(REQUEST_PLAN, plan_file, REQUEST_LOCK)
    raw_data = previous.git_bytes(PARENT_TAPE, BRANCH_FILE)
    raw = raw_data.decode("ascii")
    stop = AGE - PARENT_AGE
    births = accepted_array(raw, "births", stop)
    events = accepted_array(raw, "accepted_events", stop)
    raw_offers = accepted_array(raw, "raw", events[-1]["raw_draw"])
    physical_tape = {"birth_offset": PARENT_AGE, "terminal_absolute_birth": AGE, "terminal_birth": stop,
                     "origin": {"stage_sha256": previous.stamp(origin)}, "whole_source_stage": previous.stamp(origin),
                     "births": births, "accepted_events": events, "raw": raw_offers, "stage_sha256": events[-1]["stage_sha256"]}
    physical, history, ancestral = continue_actual(origin, original_ancestry, physical_tape)
    born, pairs = audit.archived_payers(physical_tape)
    need(len(born) == stop and born[-1] == (12, 15, HOLDER) and HOLDER not in exact.names(physical[:-1])
         and len(exact.names(physical)) == HOLDER + 1 and HOLDER not in R, "The archived holder was not introduced at this exact prefix")
    need(all(t["first_failure"] is None for t in history.values()), "A previously preserved paid antecedent stopped before age 71")
    controls = {name: rows[AGE] for name, rows in ancestral.items()}
    base, prefix = origin[:-PARENT_AGE], origin[-PARENT_AGE:]
    fresh = first_template({"base": base, "prefix": prefix, "lower_index": 5, "M": 22, "K": 30, "J": 16})
    selected = fresh["selected"]
    need(selected and selected["anchors"] == (4, 6), "Independent paid fork selection changes the archived source")
    for branch, raw_start in (("true", origin), ("null", origin[:-1])):
        name = f"matched_51_{branch}"
        arm = audit.Arm(raw_start, fresh["root_rosters"][branch], 40, 2, ((40, selected["anchors"][0], 1), (41, 32, 1)))
        actual = tuple(arm.names(p) for p in pairs)
        checked, times = replay_branch(arm, born, pairs, actual, PARENT_AGE)
        need(checked["first_failure"] is None, "A matched source-51 control stopped before the frozen prefix")
        controls[name] = times[AGE]
        history[name] = checked
    cuts = {name: controls[name].bare for name in ("omit_M", "omit_K", "omit_M_K", "omit_D", "omit_J", "omit_51_literal")}
    need(cuts["omit_51_literal"] == controls["matched_51_null"].bare and physical == controls["matched_51_true"].bare
         and physical == controls["keep_M_K"].bare == controls["matched_intact"].bare,
         "One continuation changes the real roster beyond its declared deletion")
    offers = registered_offers(physical, HOLDER)
    held = audit.held(physical)
    expected = tuple(sorted((law, p) for a, b in combinations(set(exact.names(physical)) - {HOLDER}, 2)
                            for law in [tuple(sorted((a, b, HOLDER)))] if law not in physical
                            for p in combinations(law, 2) if p in held))
    need(offers == expected and len(offers) == 280 and len({law for law, _ in offers}) == 261,
         "Independent pair-first and law-first offer enumerations disagree")
    reference = {"tape_seal": PARENT_TAPE, "tape": BRANCH_FILE, "tape_sha256": sha256(raw_data).hexdigest(),
                 "last_absolute_birth": AGE, "new_tape_raw_draws": len(raw_offers), "physical_stage_sha256": previous.stamp(physical),
                 "requested_holder": HOLDER, "last_putative_offer": events[-1], "prefix_control_anchors": selected["anchors"],
                 "paid_stage_sha256": {name: previous.stamp(arm.paid) for name, arm in controls.items()}}
    return physical, cuts, controls, offers, reference, history
