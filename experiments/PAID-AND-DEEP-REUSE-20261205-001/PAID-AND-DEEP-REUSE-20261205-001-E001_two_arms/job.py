"""Execute separately sealed donor, enrollment and reuse phases for the two cohorts."""
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path
import gzip

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
RECORD = ROOT / "research" / FAMILY.parent.name
PREVIOUS = "PROSPECTIVE-LOWER-REUSE-20261205-001"
PARENT = ROOT / "experiments" / PREVIOUS / (PREVIOUS + "-E001_fresh_growth")
DESIGN = "360999ea067b8600305d8593a3e2b07616526e8a"
PARAMS = {}


def module(name, directory=FAMILY):
    spec = spec_from_file_location("_two_fresh_" + name, directory / (name + ".py"))
    value = module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


growth = module("growth")
original = growth.registered()
Reader = module("reader", PARENT).Reader
Paid = module("paid").Paid
deep = module("deep")


def setup(params):
    PARAMS.update(params)


def cases():
    phase = PARAMS["phase"]
    arms = (PARAMS["arm"],) if "arm" in PARAMS else growth.ARMS
    groups = (int(PARAMS["group"]),) if "group" in PARAMS else growth.GROUPS
    if phase == "later" and (len(arms) != 1 or len(groups) != 1):
        raise ValueError("Open continuations in order, one group at a time per arm")
    for arm in arms:
        for group in groups:
            yield f"{phase}-{arm}-{group}", [arm, group]


def path(stem, arm, group, compressed=False):
    suffix = "json.gz" if compressed else "json"
    return OUT / stem / f"{arm}-{group}.{suffix}"


def write(path, data):
    if path.suffix != ".gz":
        original.write_record(path, data)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as fout:
        fout.write(gzip.compress(original.encode(data) + b"\n", compresslevel=5, mtime=0))


def source_id(row):
    return {k: row[k] for k in ("source_birth", "source_knot", "quartet", "old_excluded",
                                "starting_index", "starting_knot")}


def founder_id(founder):
    if founder is None:
        return None
    return {"founder_birth": founder["founder_birth"], "grown_name": founder["g"],
            "founder_knot": founder["founder_knot"], "founder_payer": founder["founder_payer"]}


def target(row):
    return {k: row[k] for k in ("birth", "knot", "axes", "holder", "replaced_slot", "word", "complement",
                                "outcome", "offer_contains_holder", "exact_16_to_14", "original_supports",
                                "every_supporting_original_survives", "restoring_cuts", "old_quartet_only_cuts")}


def missing_pairs(base, births, d):
    bare = base[:d] + base[d+1:] + births
    held = {pair for knot in bare for pair in combinations(knot, 2)}
    return [pair for pair in combinations(base[d], 2) if pair not in held]


def enroll(arm, group, donor):
    base = tuple(map(tuple, donor["base"]))
    events, trials, selected = [], [], {}
    with Reader(base) as reader:
        def observe(birth, knot, stage, *, offer):
            events.append(offer)
            rows = reader.source_candidates(birth, knot, stage, offer=offer)
            births = tuple(map(tuple, stage[len(base):]))
            for row in rows:
                attempt = dict(source_id(row), founders=[])
                trials.append(attempt)
                if arm == "paid":
                    missing = missing_pairs(base, births, row["starting_index"])
                    attempt["missing_D_pairs"] = missing
                    if len(missing) != 1:
                        attempt["status"] = "missing_D_pairs_" + str(len(missing))
                        continue
                    founders = []
                else:
                    founders = sorted(deep.formation(base, births, row, events), key=lambda f: f["g"])
                    attempt["founders"] = [dict(founder_id(f), raw_passes=f["raw_passes"]) for f in founders]
                    if not any(f["raw_passes"] for f in founders):
                        attempt["status"] = "J_not_essential" if founders else "no_earlier_grown_operand"
                        continue
                paid = Paid(base, births, row, events)
                report = paid.prepare(arm == "paid")
                attempt.update(status=report["status"], baseline_status=report["baseline"]["status"])
                if not report["passes"]:
                    continue
                matched, earlier = None, None
                if arm == "deep":
                    for f, desc in zip(founders, attempt["founders"], strict=True):
                        if not f["raw_passes"]:
                            continue
                        control = deep.Deep(base, births, row, events, f)
                        lock = control.lock()
                        desc.update(status=lock["status"], selection=lock.get("selection"))
                        if lock["passes"]:
                            matched, earlier = control, f
                            break
                    if matched is None:
                        attempt["status"] = "no_lawful_J_comparison"
                        continue
                attempt["status"] = "selected"
                reader.select_source(row)
                decision = {"source": source_id(row), "founder": founder_id(earlier),
                            "baseline": report["baseline"]["selection"], "paid_choice": report["selection"],
                            "J_choice": matched.lock()["selection"] if matched else None}
                selected.update(source=row, source_decision=decision, paid=paid.receipts(),
                                J=matched.receipts() if matched else None)
                return decision
            return None

        ledger = path("enrollment", arm, group)
        history = growth.run_enrollment(arm, group, donor=donor, observer=observe, path=ledger)
        census = {"arm": arm, "group": group, "prefixes": reader.prefixes, "summary": reader.summary(),
                  "canonical_sources": [{k: v[k] for k in ("source_birth", "quartet", "old_excluded", "starting_restorations")}
                                        for v in reader.source_rows], "attempts": trials}
    formation_file = path("formation-readings", arm, group, True)
    write(formation_file, census)
    write(path("source-control", arm, group, True), dict(enrollment=original.reference(ledger),
          stage_sha256=history["stage_sha256"], readings=original.reference(formation_file), **selected))
    return {"arm": arm, "group": group, "births": history["terminal_birth"], "raw_offers": len(history["raw"]),
            "selected": history["decision"], "trial_counts": dict(Counter(t["status"] for t in trials)),
            "coverage": census["summary"]["counts"]}


def restore(reader, base, physical, arm):
    decision = physical["decision"]
    events = physical["accepted_events"]
    stage = list(base)
    for i, (law, offer) in enumerate(zip(physical["births"], events, strict=True), 1):
        stage.append(tuple(law))
        rows = reader.source_candidates(i, law, tuple(stage), offer=offer)
    row, = (v for v in rows if source_id(v) == decision["source"])
    reader.select_source(row)
    births = physical["births"]
    paid = Paid(base, births, row, events)
    report = paid.prepare(arm == "paid")
    deep_control = None
    original.require(report["passes"] and original.encode(report["selection"]) == original.encode(decision["paid_choice"])
                     and original.encode(report["baseline"]["selection"]) == original.encode(decision["baseline"]),
                     "The funded source changed on replay")
    if arm == "deep":
        founder, = (f for f in deep.formation(base, births, row, events) if founder_id(f) == decision["founder"])
        deep_control = deep.Deep(base, births, row, events, founder)
        lock = deep_control.lock()
        original.require(lock["passes"] and original.encode(lock["selection"]) == original.encode(decision["J_choice"]),
                         "The founding comparison changed on replay")
    return paid, deep_control


def later(arm, group, donor):
    base = tuple(map(tuple, donor["base"]))
    formation = original.read(path("enrollment", arm, group))
    uses, j_counts = [], Counter()
    with Reader(base) as reader:
        paid, earlier = restore(reader, base, formation, arm)

        def observe(birth, knot, stage, *, offer):
            paid.advance(knot, offer)
            step = earlier.advance(knot, offer) if earlier else None
            readings = reader.read_later(birth, knot, stage, offer=offer)
            first = None
            for loss in sorted(readings["losses"], key=lambda v: (v["holder"], v["replaced_slot"], v["word"])):
                j = earlier.test(loss) if earlier else None
                if j is not None:
                    j_counts[j["raw_status"]] += 1
                if loss["outcome"] not in ("fixed_input_reuse", "exact_match"):
                    continue
                payer = None
                common = set()
                if earlier:
                    common = set(paid.common_pairs()) & set(step["common_public_pairs"])
                    drawn = tuple(offer["held_pair"])
                    payer = drawn if drawn in common else min(common, default=None)
                checked = paid.test(loss, common_payer=payer)
                if earlier and common and checked["passes"]:
                    j = earlier.test(loss, checked)
                trial = {"use": target(loss), "baseline_paid": checked["baseline"]["passes"],
                         "revised_paid": checked["revised"]["passes"] if checked["revised"] else None,
                         "common_payer": checked["common_payer"], "baseline_payer": checked["baseline"]["common_payer"],
                         "J_payer": j.get("common_payer") if j else None, "J_raw": j["raw_status"] if j else None,
                         "J_paid": j["passes"] if j else None, "status": checked["status"]}
                qualifies = bool(j["passes"] and common) if earlier else (
                    checked["revised"]["passes"] and checked["strict_all_survive"] and loss["outcome"] == "exact_match")
                trial["qualifies"] = qualifies
                uses.append(trial)
                if qualifies and first is None:
                    first = trial
            return first

        history = growth.run_later(arm, group, donor=donor, enrollment=formation, observer=observe, path=path("later", arm, group))
        summary = {"arm": arm, "group": group, "selected": formation["decision"], "terminal_birth": history["terminal_birth"],
                   "later_births": len(history["new_accepted_events"]), "later_offers": len(history["raw"])-len(formation["raw"]),
                   "decision": history["decision"], "uses": uses, "coverage": reader.summary()["counts"],
                   "nearest": reader.summary()["nearest_losses"], "paid_endpoint": paid.finish(), "J_checks": dict(j_counts),
                   "first_J_failure": earlier.first_paid_failure if earlier else None}
        write(path("later-readings", arm, group, True), dict(prefixes=reader.prefixes, readings=reader.later_rows,
              paid=paid.receipts(), J=earlier.receipts() if earlier else None, summary=summary))
        write(path("summary", arm, group), summary)
    return {k: summary[k] for k in ("arm", "group", "later_births", "terminal_birth", "coverage", "decision", "J_checks")}


def run(case_id, case):
    arm, group = case
    phase = PARAMS["phase"]
    original.check_seal(DESIGN, (FAMILY / "contract.json", RECORD / "preregistration.md"))
    original.check_seal(PARAMS["code"], tuple(FAMILY / (name + ".py") for name in ("growth", "paid", "deep")))
    original.check_seal(PARAMS.get("driver", PARAMS["code"]), (FAMILY / "job.py",))
    if phase == "donors":
        donor = growth.select_donor(arm, group, path=path("donors", arm, group))
        return {k: donor[k] for k in ("arm", "group", "outcome", "seed_count", "base_sha256")}
    donor_file = path("donors", arm, group)
    original.check_seal(PARAMS["donors"], (donor_file, OUT / "donor-summary.json"))
    donor = original.read(donor_file)
    if donor["outcome"] != "selected":
        return {"arm": arm, "group": group, "status": "no eligible lower layer"}
    if phase == "enroll":
        return enroll(arm, group, donor)
    if phase != "later":
        raise ValueError(phase)
    sources = OUT / "enrollment-summary.json"
    original.check_seal(PARAMS["enrollment"], (sources, path("enrollment", arm, group),
                        path("source-control", arm, group, True), path("formation-readings", arm, group, True)))
    records = original.read(sources)["groups"]
    current, = (r for r in records if (r["arm"], r["group"]) == (arm, group))
    if not current.get("selected"):
        return {"arm": arm, "group": group, "status": "no enrolled source"}
    for prior in records:
        if prior["arm"] == arm and prior["group"] < group and prior.get("selected"):
            completed = original.read(path("summary", arm, prior["group"]))
            original.require(not completed["decision"], "The registered stop in this arm has been reached")
    return later(arm, group, donor)
