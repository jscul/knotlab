"""Three separately sealed growing windows for the prospective paired-source study."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
TICKET = FAMILY.parent.name
OUT = ROOT / "artifacts" / TICKET / FAMILY.name
RECORD = ROOT / "research" / TICKET
PREVIOUS = "DIRECT-DEEP-REUSE-20261205-001"
PRIOR = ROOT / "experiments" / PREVIOUS / (PREVIOUS + "-E001_direct")
DESIGN = "28a624135df28ececc62a16b935475b630a71b5f"
PARAMS = {}


def module(name, directory):
    spec = spec_from_file_location("_two_sources_" + name, directory / (name + ".py"))
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


old = module("job", PRIOR)
growth = module("growth", FAMILY)
paired = module("paired", FAMILY)
engine = old.original
write = old.write


def path(category, group, zipped=False):
    return OUT / category / (f"group-{group}.json" + (".gz" if zipped else ""))


def setup(params):
    PARAMS.update(params)


def cases():
    phase = PARAMS["phase"]
    groups = [int(PARAMS["group"])] if "group" in PARAMS else list(growth.GROUPS)
    engine.require(phase != "later" or len(groups) == 1, "Open only one later window at a time")
    for group in groups:
        yield f"{phase}-{group}", group


def enrollment(group, donor):
    base = tuple(map(tuple, donor["base"]))
    events, attempts, chosen = [], [], {}
    with old.previous.Reader(base) as reader:
        def observe(birth, knot, stage, *, offer):
            events.append(offer)
            choices = reader.source_candidates(birth, knot, stage, offer=offer)
            births = tuple(map(tuple, stage[len(base):]))
            for source in choices:
                firsts = sorted(old.actual.formation(base, births, source, events), key=lambda f: f["g"])
                trial = dict(old.previous.source_id(source),
                             founders=[dict(old.previous.founder_id(f), raw_passes=f["raw_passes"]) for f in firsts])
                attempts.append(trial)
                if not any(f["raw_passes"] for f in firsts):
                    trial["status"] = "J_not_essential" if firsts else "no_earlier_grown_operand"
                    continue
                controls = old.select_paid(base, births, source, events, firsts, trial)
                if controls:
                    f, paid, introducing = controls
                    trial["status"] = "selected"
                    reader.select_source(source)
                    decision = {"source": old.previous.source_id(source), "founder": old.previous.founder_id(f),
                                "baseline": paid.prepare(False)["baseline"]["selection"], "J_choice": introducing.lock()["selection"]}
                    chosen.update(source=source, source_decision=decision, paid=paid.receipts(), J=introducing.receipts())
                    return decision
            return None

        physical = growth.enroll(group, donor=donor, observer=observe, path=path("enrollment", group))
        census = {"prefixes": reader.prefixes, "summary": reader.summary(), "attempts": attempts,
                  "canonical_sources": [{k: v[k] for k in ("source_birth", "quartet", "old_excluded", "starting_restorations")}
                                        for v in reader.source_rows]}
    write(path("formation-readings", group, True), census)
    write(path("source-control", group, True), {"group": group, "stage_sha256": physical["stage_sha256"], **chosen})
    return {"group": group, "M": physical["terminal_birth"] if physical["decision"] else None,
            "births": physical["terminal_birth"], "draws": len(physical["raw"]), "decision": physical["decision"],
            "attempts": dict(Counter(v["status"] for v in attempts)), "coverage": census["summary"]["counts"]}


def start_controls(reader, base, formation):
    paid, introducing = old.replay_source(reader, base, formation)
    switches = paired.Paired(base, formation, reader.active_source, paid, introducing)
    return paid, introducing, switches


def advance(controls, age, law, event):
    paid, introducing, switches = controls
    md = paid.advance(law, event)["baseline"]
    j = introducing.advance(law, event)
    return switches.advance(age, law, event, md, j)


def repeat_phase(group, donor, formation):
    base = tuple(map(tuple, donor["base"]))
    with old.previous.Reader(base) as reader:
        controls = start_controls(reader, base, formation)
        def observe(age, law, stage, *, offer):
            # Only the two original words and the comparison histories enter first-K selection.
            row = advance(controls, age, law, offer)
            return row.get("first_repeat")
        physical = growth.repeat(group, donor=donor, enrollment=formation, observer=observe, path=path("repeat", group))
        paid, introducing, switches = controls
        write(path("repeat-control", group, True), {"group": group, "pair": switches.receipts(),
                "J": introducing.receipts(), "paid": paid.receipts(), "stage_sha256": physical["stage_sha256"]})
    return {"group": group, "M": formation["terminal_birth"], "K": physical["terminal_birth"] if physical["decision"] else None,
            "end": physical["terminal_birth"], "births": len(physical["new_accepted_events"]),
            "draws": len(physical["raw"])-len(formation["raw"]), "decision": physical["decision"]}


def replay_repeat(reader, base, formation, repeat, controls):
    m = formation["terminal_birth"]
    stage = base + tuple(map(tuple, formation["births"]))
    first = None
    for age, (law, event) in enumerate(zip(repeat["births"][m:], repeat["accepted_events"][m:], strict=True), m+1):
        law = tuple(law)
        stage += (law,)
        # Move the native reader's prefix without reading an earlier target.
        reader._accepted(age, law, stage, event)
        decision = advance(controls, age, law, event).get("first_repeat")
        if decision is not None:
            engine.require(first is None and age == repeat["terminal_birth"], "First K differs at replay")
            first = decision
    engine.require(first and engine.encode(first) == engine.encode(repeat["decision"]), "Different source-only K on replay")


def later_phase(group, donor, formation, repeat):
    base = tuple(map(tuple, donor["base"]))
    counts = Counter()
    events, losses = [], []
    with old.previous.Reader(base) as reader:
        controls = start_controls(reader, base, formation)
        paid, introducing, switches = controls
        replay_repeat(reader, base, formation, repeat, controls)
        def observe(age, law, stage, *, offer):
            prefix = advance(controls, age, law, offer)
            seen = reader.read_later(age, law, stage, offer=offer)
            counts["readings"] += len(seen["panels"])
            counts["direct_readings"] += sum(panel["offer_contains_holder"] for panel in seen["panels"])
            events.append({"birth": age, "knot": law, "offer": offer, "pair_prefix": prefix})
            winner = None
            for loss in sorted(seen["losses"], key=lambda v: (v["holder"],v["replaced_slot"],v["word"])):
                score = switches.test(loss)
                item = {**score, "birth": age, "knot": law, "offer": offer["held_pair"], "axes": loss["axes"],
                        "holder": loss["holder"], "slot": loss["replaced_slot"], "signs": [loss["word"],loss["complement"]],
                        "before": loss["before_mask"].bit_count(), "after": loss["after_mask"].bit_count()}
                losses.append(item)
                if item["primary"] and winner is None:
                    winner = item
            return winner
        physical = growth.later(group, donor=donor, repeat=repeat, observer=observe, path=path("later", group))
        summary = {"group": group, "M": formation["terminal_birth"], "K": repeat["terminal_birth"],
                   "end": physical["terminal_birth"], "births": len(physical["new_accepted_events"]),
                   "draws": len(physical["raw"])-len(repeat["raw"]), "decision": physical["decision"],
                   "coverage": dict(counts), "losses": losses}
        write(path("later-readings", group, True), {"summary": summary,"readings":reader.later_rows,
              "prefixes":events, "pair":switches.receipts(), "paid":paid.receipts(), "J":introducing.receipts()})
        write(path("summary", group), summary)
    return {k:v for k,v in summary.items() if k != "losses"} | {"loss_count":len(losses)}


def run(case_id, group):
    phase = PARAMS["phase"]
    engine.check_seal(DESIGN,(FAMILY/"contract.json", RECORD/"preregistration.md"))
    engine.check_seal(PARAMS["code"],tuple(FAMILY/(name+".py") for name in ("growth","paired","job")))
    if phase == "donors":
        donor = growth.select_donor(group, path=path("donors",group))
        return {k:donor[k] for k in ("group","outcome","seed_count","seed","base_sha256")}
    donorfile = path("donors",group)
    engine.check_seal(PARAMS["donors"],(donorfile,OUT/"donor-summary.json"))
    donor = engine.read(donorfile)
    if donor["outcome"] != "selected":
        return {"group":group,"skipped":"no eligible donor"}
    if phase == "enroll":
        return enrollment(group,donor)
    form = path("enrollment",group)
    engine.check_seal(PARAMS["sources"],(form,path("source-control",group,True),OUT/"enrollment-summary.json"))
    formation = engine.read(form)
    if not formation["decision"]:
        return {"group":group,"skipped":"no source"}
    if phase == "repeat":
        return repeat_phase(group,donor,formation)
    engine.require(phase == "later","Unknown growth phase")
    repeatfile = path("repeat",group)
    engine.check_seal(PARAMS["repeats"],(repeatfile,path("repeat-control",group,True),OUT/"repeat-summary.json"))
    disposition = engine.read(OUT/"repeat-summary.json")["groups"]
    for prev in disposition:
        if prev["group"] < group and prev.get("K") is not None:
            engine.require(not engine.read(path("summary",prev["group"]))["decision"],"An earlier paired source already won")
    repeat = engine.read(repeatfile)
    if not repeat["decision"]:
        return {"group":group,"skipped":"no K"}
    return later_phase(group,donor,formation,repeat)
