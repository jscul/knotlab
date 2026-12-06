"""Replay closed actual or enumerated fixtures without starting a proposer."""

from copy import copy
from hashlib import sha256
import gzip
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

import reading as m


L_CODE = "be77c53e887ec501e3e1d933c138d3fc07120c51"
H_CODE = "ec3aea5c0ea58d8fd3afae83da7ff7229ae88aa0"
H_SEAL = "f0071418c3e33f82a9d45f0a1c82bacf726de8a1"
I_SEAL = "f65c305929f2dd6817129c06769202d6f6cff8ac"
D_SCIENCE = "9dcec69ca7c06da7056d8542fc7c4105355b9df0"


def artifact(letter, family, name):
    ticket = m.PREFIX + letter
    return Path("artifacts", ticket, f"{ticket}-E001_{family}", name)


def blob(revision, path):
    return check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=m.ROOT)


def raw(revision, path):
    value = blob(revision, path)
    return json.loads(gzip.decompress(value) if path.suffix == ".gz" else value)


def spelling(law, payer, third):
    return tuple(law), tuple(payer), third


def L_replay():
    fixed = m.fixed()
    source = raw(L_CODE, artifact("L", "free_marks", "sources/group-4.json.gz"))["origin"]
    cfg = source["configuration"]
    roles = {"bare_R": {"axes": cfg["R"], "holder": cfg["g"], "birth": 68},
             **{role: {"axes": cfg["Q"], "holder": None, "birth": cfg["M"]} for role in ("omit_D", "omit_J")}}
    alignment = {w: {"bare_R": w, **{role: row["Q"] for role in ("omit_D", "omit_J")}} for w, row in cfg["alignment"].items()}
    archived = {**fixed, "birth": 68, "phase": "two_grown", "stage": source["stage"], "stage_sha256": source["source_stage_sha256"],
                "births": source["births"], "events": source["events"], "axes": cfg["R"], "words": cfg["R_words"],
                "youngest": cfg["g"], "routes": roles, "alignment": alignment, "neutral_roles": {"fresh_null": "bare_R"},
                "layouts": source["paid"], "cuts": source["cuts"]}
    reader = m.enroll(archived)
    tape = raw(L_CODE, artifact("L", "free_marks", "suffixes/rep-1-group-4/physical.json.gz"))
    menu_seconds = []
    for event in tape["absolute_accepted_events"]:
        entered = perf_counter()
        menu = reader.menu()
        menu_seconds.append(perf_counter() - entered)
        actual = spelling(event["knot"], event["held_pair"], event["third"])
        expected = next((r for r in menu["qualified"] if spelling(r["knot"], r["payer"], r["third"]) == actual), None)
        law = tuple(event["knot"])
        decision = reader.observe(event["birth"], law, reader.stage + (law,), offer=event)
        m.require(bool(decision) == bool(expected) == (event["birth"] == 80), "The archived first actual mark changed")
        if expected:
            m.require(m.panel_key(decision) == m.panel_key(expected), "The archived menu and active reader select different panels")
    m.require(m.mark_key(decision) == m.mark_key(fixed["mark"]), "The selected b80 mark differs")
    prepared = reader.prepare_next(decision)
    constructed = prepared["origin"]
    for key in ("stage_sha256", "stage", "cuts", "layouts", "axes", "words", "routes", "alignment", "neutral_roles"):
        m.require(json.dumps(constructed[key], sort_keys=True) == json.dumps(fixed[key], sort_keys=True),
                  f"The generic re-enrollment differs from the independently prepared b80 receipt for {key}")
    fresh = m.enroll(fixed, verified_parent=decision)
    menu = fresh.menu()
    m.require(not menu["qualified"] and "permanent_zero" not in menu and all(not s["blocked"] for s in menu["source_signs_by_slot"].values()),
              "An empty unborn-holder menu must leave both signed source slots live")
    return {"draws_replayed_from_archive": len(tape["raw"]), "mark": decision, "enrolled_roles_b80": len(fresh.roles),
            "archived_menu_seconds": {"max": max(menu_seconds), "mean": sum(menu_seconds) / len(menu_seconds)}}


def translate(reader, stage, base, births, events, mark, config, relation, role_sources, holders, neutral):
    """Adapt a closed fixture without altering a roster, role or signed orientation."""
    axes = config[relation]
    return {**m.fixed(), "birth": mark["birth"], "phase": m.RUNGS[sum(x >= 27 for x in axes)], "stage": stage,
            "base": base, "births": births, "events": events, "stage_sha256": m.sat.stamp(stage), "mark": mark,
            "axes": axes, "words": config[relation + "_words"], "youngest": mark["holder"],
            "routes": {role: {"axes": config[ref], "holder": holders[ref], "birth": mark["birth"]} for role, ref in role_sources.items()},
            "alignment": {w: {role: row[ref] for role, ref in role_sources.items()} for w, row in config["alignment"].items()},
            "neutral_roles": neutral, "cuts": reader.cuts, "layouts": {r: arm.export() for r, arm in reader.arms.items()},
            "root_Q": config["Q"], "context_role": {name: reader.cuts[name] for name in ("omit_M", "omit_D", "omit_J")}}


def known_option(origin, introduction, closing):
    """Test an already issued unobserved spelling by the prospective menu alone."""
    reader = m.enroll(origin)
    law, payer = tuple(introduction["knot"]), tuple(introduction["held_pair"])
    name = introduction["third"]
    trial = copy(reader)
    trial.stage, trial.age, trial.born = reader.stage + (law,), reader.age + 1, {name: reader.age + 1}
    trial.arms = {r: arm.fork(r) for r, arm in reader.arms.items()}
    for arm in trial.arms.values():
        mapped = arm.names(payer)
        m.require(any(set(mapped) < set(k) for k in arm.stage), "An archived introduction loses its payer")
        arm.stage += (arm.names(law),)
        m.require(reader.book.check(arm.stage)["passes"], "An archived introduction loses its whole-stage gate")
    m.sat.verify_maps(trial.stage, trial.cuts, trial.arms, m.engine.source.width(trial.stage))
    started = perf_counter()
    menu = trial.menu()
    found = [r for r in menu["qualified"] if spelling(r["knot"], r["payer"], r["third"]) == closing]
    m.require(len(found) == 1, f"Missing a closed positive in {reader.rung}")
    return {"tier": reader.rung, "phase_start": reader.age, "roles": len(reader.roles), "introduction": law,
            "closing": closing, "reading": m.panel_key(found[0]), "menu_seconds": perf_counter() - started}


def deeper_archive():
    h = m.imported("H", "free_after_all_grown", "reading", H_CODE)
    stop = raw(D_SCIENCE, artifact("D", "shortest", "six/stop.json"))["full_witness"]
    journal = blob(D_SCIENCE, artifact("D", "shortest", "six/" + stop["journal"]))
    entry = json.loads(journal.splitlines()[stop["fresh_intro_rank"] - 1])
    root = h.prefix.Prefix.source_58()
    branch = h.six.paths()[1][stop["root_rank"] - 1]
    trial = h.six.replay_introduction(root, branch.first_intro)
    first, first_mark, offer = root.play(trial, h.six.retained_choice(branch.first_choice))
    _, following = root.prepare(first, first_mark, branch.first_intro["offer"], offer)
    rec = following.reader
    s = translate(rec, rec.stage, root.source["base"], following.births, following.events, first_mark, rec.settings, "S",
                  {"omit_mark": "S", "bare_K": "R", "omit_D": "Q", "omit_J": "Q"},
                  {"S": first_mark["holder"], "R": 44, "Q": None}, {"fresh_null_mark": "omit_mark", "fresh_null": "bare_K"})
    three = known_option(s, branch.second_intro["offer"], h.six.choice_key(branch.second_choice))

    parent, events = h.six.licensed_root(root, branch)
    mark = branch.second_mark["mark"]
    t = translate(parent, parent.stage, root.source["base"], parent.stage[len(root.source["base"]):], root.events + events, mark,
                  parent.settings, "T", dict(h.third.ROUTES), {"T": 46, "S": 45, "R": 44, "Q": None}, h.third.NEUTRALS)
    close = entry["witness"]["closing_offer"]
    four = known_option(t, entry["introduction"]["offer"], spelling(close["knot"], close["held_pair"], close["third"]))

    endpoint = h.fixed()
    oo = endpoint.origin
    w = translate(endpoint, endpoint.stage, oo["base"], oo["births"], oo["events"], oo["mark"], endpoint.settings, "W", h.ROUTES,
                  {"W": 47, "T": 46, "S": 45, "R": 44, "Q": None}, h.NEUTRAL)
    case = next(row for row in raw(I_SEAL, artifact("I", "next_grown", "census.json.gz"))["all_donors"] if row["witnesses"])
    close = case["witnesses"][0]["offer"]
    repeated = known_option(w, case["introduction"]["offer"], spelling(close["knot"], close["held_pair"], close["third"]))

    stopped = m.enroll(w)
    last = raw(H_SEAL, artifact("H", "free_after_all_grown", "history.json.gz"))["physical"]
    for event in last["accepted_events"]:
        law = tuple(event["knot"])
        m.require(stopped.observe(event["birth"], law, stopped.stage + (law,), offer=event) is None, "The archived H miss became a primary")
    closure = stopped.menu().get("permanent_zero")
    m.require(stopped.age == 74 and len(closure["slot_failures"][stopped.slots[0]]) == 2
              and all(x["role"] == "omit_D" for x in closure["slot_failures"][stopped.slots[0]]), "The archived invariant two-sign closure failed")
    return {"positive_archived_paths": (three, four, repeated), "signed_stop_replay": closure}


if __name__ == "__main__":
    start = perf_counter()
    result = {"source_and_actual_mark_calibration": L_replay(), "older_positive_and_negative_controls": deeper_archive(),
              "new_draws": 0, "seconds": perf_counter() - start,
              "reader_sha256": sha256(Path(m.__file__).read_bytes()).hexdigest()}
    print(json.dumps(result, indent=2))
