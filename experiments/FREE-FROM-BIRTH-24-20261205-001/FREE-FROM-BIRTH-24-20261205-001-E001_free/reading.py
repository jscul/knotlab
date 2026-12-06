"""Attach the sealed enrollment and transfer readers to the fixed birth-24 prefix."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output


ROOT = Path(__file__).resolve().parents[3]
PRIOR = "FROM-UNSELECTED-LAYERS-20261205-001"
FAMILY = f"{PRIOR}-E001_free"
CLOSURE = "a4c8187fc29c4cd301a2f54cc30d7b493e9d36db"
ARCHIVE = f"artifacts/{PRIOR}/{FAMILY}"
GROUP, M, J, D_INDEX = 2, 24, 20, 13
M_KNOT, M_PAYER = (8, 21, 28), (8, 21)
J_KNOT, J_PAYER = (14, 23, 28), (14, 23)
D = (4, 13, 21)
Q, Q_WORDS = (3, 4, 18, 25), ("0110", "1001")
STAGE_SHA256 = "2af4116ba2ec3620ecade5a51f5220cd6382bbf50639635b6bd273a99402cdf2"
ORDINARY_FIELDS = ("birth", "raw_draw", "held_pair", "third", "knot", "verdict", "gate_reason",
                   "payer_roster_indices", "stage_sha256")


def sealed_module(name, path):
    path = Path(path)
    raw = check_output(["git", "show", f"{CLOSURE}:{path.as_posix()}"], cwd=ROOT)
    if (ROOT / path).read_bytes() != raw:
        raise ValueError(f"The inherited reader differs from its seal: {path}")
    spec = spec_from_file_location(name, ROOT / path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


source = sealed_module("b383_sealed_source", f"experiments/{PRIOR}/{FAMILY}/source.py")
transfer = sealed_module("b383_sealed_transfer", f"experiments/{PRIOR}/{FAMILY}/transfer.py")
read, require = source.read, source.require


@cache
def _closed_prefix():
    donor, donor_ref = source.request.recorded(CLOSURE, f"{ARCHIVE}/donors/group-{GROUP}.json")
    formation, formation_ref = source.request.recorded(CLOSURE, f"{ARCHIVE}/formation/group-{GROUP}.json")
    require(donor["group"] == formation["group"] == GROUP and formation["terminal_birth"] == M
            and len(formation["births"]) == len(formation["accepted_events"]) == M
            and formation["stage_sha256"] == STAGE_SHA256 and formation["phase"] == "enrollment",
            "The sealed enrollment does not end at the fixed M")
    return donor, formation, (donor_ref, formation_ref)


def _event_contract(events, saved):
    def key(row):
        return json.dumps({field: row[field] for field in ORDINARY_FIELDS}, sort_keys=True)

    require(all(key(row) == key(old) and row.get("absolute_birth", old["birth"]) == old["birth"]
                for row, old in zip(events, saved, strict=True)), "The supplied prefix changes a recorded physical payer or birth")


def source_checks(state):
    """Compact certificate of the inherited source and all source-only lower choices."""
    require(state.M is not None and state.K is None and state.N is None and len(state.births) == M,
            "The fixed source certificate applies immediately after birth 24")
    record = state.comparison.base.prepare()
    exceptions = record["chronology"]["changed_prior_payers"]
    require([(row["birth"], tuple(row["drawn"]), tuple(row["chosen"])) for row in exceptions] == [(7, (4, 13), (13, 26))]
            and tuple(exceptions[0]["chosen_donors"][0]["knot"]) == (5, 13, 26),
            "The inherited lower control's earlier payer no longer agrees")
    options = state.prepared["dispositions"]
    choices = [(tuple(row["pair"]), row["passes"], (row["selection"] or {}).get("x"), (row["selection"] or {}).get("c"))
               for row in options]
    require(choices == [((4, 21), True, 4, 12), ((13, 21), True, 13, 2)] and state.request_seen is None,
            "The sealed first lower-payment shadows changed at enrollment")
    snapshot = state.switches.after
    q_states = {name: source.paired.source_signs(roster, snapshot["width"], Q, Q_WORDS)
                for name, roster in snapshot["raw"].items()}
    require(not any(q_states["keep_M_K"].values()) and all(all(q_states[name].values()) for name in ("omit_M", "omit_D", "omit_J"))
            and not state.switches.first_failure and not state.switches.steps,
            "The enrolled Q, complete legal controls, or the untouched suffix differs")
    return {"mark": state.M, "actual_M_payer": M_PAYER, "actual_J_payer": J_PAYER,
            "inherited_lower_payer_changes": exceptions, "precomputed_lower_pairs": options,
            "request_already_seen": None, "Q_signed_states": q_states,
            "paid_prefix_sha256": {name: read.stamp(roster) for name, roster in snapshot["paid"].items()}}


def start(base, births, events):
    """Verify and replay only the fixed 24 accepted births before observing fresh offers."""
    donor, formation, _ = _closed_prefix()
    base, births, events = read.laws_of(base), read.laws_of(births), tuple(events)
    require(base == read.laws_of(donor["base"]) and len(base) == 34 and base[D_INDEX] == D
            and births == read.laws_of(formation["births"]) and len(births) == len(events) == M
            and births[J - 1] == J_KNOT and births[-1] == M_KNOT and read.stamp(base + births) == STAGE_SHA256,
            "The supplied source is outside the frozen B381 history")
    _event_contract(events, formation["accepted_events"])
    require(tuple(events[-1]["held_pair"]) == M_PAYER and events[-1]["third"] == 28
            and tuple(events[J - 1]["held_pair"]) == J_PAYER and events[J - 1]["third"] == 28,
            "The M or introducing birth has a different actual pair or third")
    state = source.Source.replay(base, births, events, prepare_local=transfer.prepare_local)
    require(json.loads(json.dumps(state.M)) == formation["decision"]
            and state.founder["founder_birth"] == J and tuple(state.founder["founder_knot"]) == J_KNOT
            and tuple(state.founder["founder_payer"]) == J_PAYER and state.founder["g"] == 28,
            "The inherited early selection has different roles or chronology")
    source_checks(state)
    return state


def continuation(origin):
    """Use the enrolled layouts and absolute birth ages for the later-use reader."""
    return transfer.observer(origin)
