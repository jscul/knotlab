"""Exercise Q prospectivity and pricing on sealed J and L tapes, without RNG."""

import gzip
import json
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import resource
from tempfile import TemporaryDirectory
from time import perf_counter
from importlib.util import module_from_spec, spec_from_file_location


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Q = HERE.parent.name
JOB = ROOT / "experiments" / Q / f"{Q}-E001_weighting/job.py"
spec = spec_from_file_location("q_scoring_calibration_job", JOB)
job = module_from_spec(spec)
spec.loader.exec_module(job)
L = "GROWN-RECURSION-20261205-001L"
L_SEAL = "be77c53e887ec501e3e1d933c138d3fc07120c51"


def record(seal, relative):
    data = job.sealed(seal, relative)
    return json.loads(gzip.decompress(data) if relative.suffix == ".gz" else data)


def archive(group, leaf):
    return record(job.J_RESULTS, Path("artifacts") / job.J_FAMILY / f"streams/group-{group}/{leaf}")


def base_of(group):
    return tuple(map(tuple, record(job.J_RESULTS, Path("artifacts") / job.J_FAMILY / f"donors/group-{group}.json")["base"]))


class RecordedPhysical:
    CAPS = {"M": 64, "R": 64, "use": 47}

    def __init__(self, engine, base, tapes):
        self.engine, self.base, self.tapes = engine, base, tapes

    def registered(self):
        return self.engine

    def phase(self, phase, donor, authority, observer, path, *, parent=None):
        file = self.tapes[phase]
        stage = self.base
        start = 0 if parent is None else parent["terminal_birth"]
        for law, event in zip(file["births"], file["accepted_events"], strict=True):
            stage += (tuple(law),)
            if event["birth"] <= start:
                continue
            decision = observer(event["birth"], tuple(law), stage, offer=event)
            if decision:
                break
        age = event["birth"]
        last_raw = event["raw_draw"]
        raw = [row for row in file["raw"] if row[0] <= last_raw]
        assert raw[-1][1] == age and raw[-1][5] == "accepted"
        return {"decision": decision, "terminal_birth": age, "raw": raw, "raw_sha256": self.engine.digest(raw),
                "births": file["births"][:age], "accepted_events": file["accepted_events"][:age],
                "stage_sha256": self.engine.digest(stage)}


def denominator_crosscheck(group, phase, math):
    base, tape = base_of(group), archive(group, f"{phase}.json")
    rows = archive(group, f"{phase}-menus.json.gz")["menus"]
    extrema = (rows[0], max(rows, key=lambda x: x["menu"]["qualified_spellings"]), rows[-1])
    masses = []
    for node in extrema:
        stage = base + tuple(map(tuple, tape["births"][:node["next_birth"]-1]))
        dist = job.pricing.Distribution(stage)
        _, price = job.pricing.menu_choices(stage, dist, node["menu"])
        assert all(sum(dist.pair_price(pair)[arm] for pair in dist.pairs) == 1 for arm in job.ARMS)
        assert all(dist.pair_price(pair)[arm] == math.pair_probability(arm, pair, stage)
                   for arm in job.ARMS for pair in dist.pairs)
        alternatives = [row["payer"] for row in node["menu"]["qualified"]]
        latest = sum(dist.newest in pair for pair in alternatives)
        expected = price["uniform"] if not dist.incident else (
            price["uniform"] / 2 + latest * Fraction(9, 20 * len(dist.incident) * dist.width))
        assert expected == price["newest_pair"]
        masses.append({"prebirth": node["next_birth"], **dist.metadata(), "qualified": len(alternatives),
                       "qualified_incident": latest, "mass": job.pricing.as_prices(price)})
    return masses


def compare_prefix(got, old, key):
    old_by_age = {r["next_birth"]: r for r in old["menus"]}
    mask_keys = ("qualified_spellings", "exact_raw_mass", "pre_stage_sha256")
    for row in got["menus"]:
        expected = old_by_age[row["next_birth"]]
        current = row["menu"]
        assert all(current[k] == expected["menu"][k] for k in mask_keys), row["next_birth"]
        assert current["qualified"] == expected["menu"]["qualified"], (key, row["next_birth"])


def run_group_5(engine, source, receiver, scratch):
    group, base = 5, base_of(5)
    records = {phase: archive(group, f"{phase}.json") for phase in job.PHASES}
    producer = RecordedPhysical(engine, base, records)
    reader = source.Source(base)
    started = perf_counter()
    m = producer.phase("M", None, None, reader.observe, None)
    m_prices = job.initial_phase(m, base, m["decision"])
    assert m["terminal_birth"] == 23
    pay = job.source_payment(reader)
    m_summary = job.mark_summary(m["decision"], m["accepted_events"][-1], base + tuple(map(tuple, m["births"][:-1])))
    assert m_prices["actual_M_spelling_price"] == m_summary["actual_spelling_prices_both_kernels"]
    m_seconds = perf_counter() - started
    began = perf_counter()
    r, r_totals, r_stop = job.price_phase("R", reader, None, None, scratch, m, producer)
    r_seconds = perf_counter() - began
    assert r["terminal_birth"] == 49 and r_stop["status"] == "complete_actual_mark"
    historical_payers = job.historical_payments(reader, pay)
    r_summary = job.mark_summary(reader.R, r["accepted_events"][-1], base + tuple(map(tuple, r["births"][:-1])))
    compare_prefix(json.loads(gzip.decompress((scratch / "R-menus.json.gz").read_bytes())), archive(group, "R-menus.json.gz"), "R")
    began = perf_counter()
    receiving = receiver.Receiver(reader.origin())
    u, use_totals, use_stop = job.price_phase("use", receiving, None, None, scratch, r, producer)
    use_seconds = perf_counter() - began
    got = json.loads(gzip.decompress((scratch / "use-menus.json.gz").read_bytes()))
    compare_prefix(got, archive(group, "use-menus.json.gz"), "use")
    assert u["terminal_birth"] == 56 and use_stop["status"] == "irreversible"
    assert got["irreversible"]["unused_next_offer_menu"]["next_birth"] == 57
    assert use_totals["receiving_raw_offers_with_measured_pair_risk"] == use_totals["raw_offers"]
    immediately_stopped = job.pricing.DualMenus("use", receiving, receiving.age + 1, engine.digest).receipt()
    assert immediately_stopped["totals"]["raw_offers"] == 0 and not immediately_stopped["menus"]
    phases = {"M": m_prices["totals"], "R": r_totals, "use": use_totals}
    for row in (r_totals, use_totals):
        row.pop("menu_receipt")
    return {"group": group, "M": m_summary, "R": r_summary, "use_stop": use_stop, "historical_payers": historical_payers,
            "phases": phases, "reinitialized_at_irreversible_prefix_draws": 0,
            "seconds": {"M": m_seconds, "R": r_seconds, "use": use_seconds}}


def positive_at_80(engine, receiver):
    group = 4
    origin = archive(group, "receiving-source.json.gz")
    assert origin["birth"] == 68
    copy = L + "-E001_free_marks"
    p = Path("artifacts", L, copy, "suffixes/rep-1-group-4/physical.json.gz")
    tape = record(L_SEAL, p)
    started = perf_counter()
    reading = receiver.Receiver(origin)
    observed = job.pricing.DualMenus("use", reading, origin["birth"] + 47, engine.digest)
    stage, decision = reading.stage, None
    for law, event in zip(tape["births"], tape["absolute_accepted_events"], strict=True):
        stage += (tuple(law),)
        decision = observed.observe(event["birth"], law, stage, offer=event)
        if decision:
            break
    raw = [[row[0], origin["birth"] + row[1], *row[2:]] for row in tape["raw"]]
    receipt = observed.receipt({"raw": raw, "raw_sha256": engine.digest(raw)})
    assert decision == {**tape["decision"], "knot": tuple(tape["decision"]["knot"]), "payer": tuple(tape["decision"]["payer"]),
                        "axes": tuple(tape["decision"]["axes"]), "words": tuple(tape["decision"]["words"])}
    assert not receipt["disagreements"] and receipt["totals"]["qualified_offers_accepted"] == 1 and len(raw) == 49
    assert reading.age == 80 and all(arm.first_failure is None for arm in reading.arms.values())
    mark = job.mark_summary(decision, tape["absolute_accepted_events"][-1], stage[:-1])
    winner = next(row for row in reading.losses if row["complete"])
    assert winner["paid_witnesses"] and winner["signed"]
    assert all(layout.export()["roster"] == layout.stage for layout in reading.arms.values())
    assert mark["grown_in_knot"] == [33, 40, 48] and mark["grown_in_reading"] == [39,48]
    return {"mark": mark, "totals": receipt["totals"], "receiving_controls": list(reading.arms), "seconds": perf_counter() - started}


def main():
    job.enforce_budget()
    started = perf_counter()
    physical, source, receiving = job.readers()
    engine = physical.registered()
    check = job.physical_module()
    base = base_of(5)
    cold = job.pricing.Distribution(base)
    payer = min(cold.pairs)
    assert cold.newest is None and cold.pair_price(payer)["uniform"] == cold.pair_price(payer)["newest_pair"]
    assert sum(cold.price(payer, third)["uniform"] for third in range(cold.width + 1)) == cold.uniform
    with TemporaryDirectory(prefix="grown-q-closed-calibration-") as work:
        j5 = run_group_5(engine, source, receiving, Path(work))
    l80 = positive_at_80(engine, receiving)
    cost = sum(j5["seconds"].values())
    report = {"authority": {"J_code": job.J_CODE, "J_closed_tapes": job.J_RESULTS, "L_b80_closed_tape": L_SEAL},
              "study_new_draws": 0, "actual_m_and_r_then_first_irreversible": j5, "actual_U_positive": l80,
              "independent_native_pair_probability_cross_checks": {"formation": denominator_crosscheck(4, "R", check),
                                                                   "receiving": denominator_crosscheck(4, "use", check)},
              "measurement": {"elapsed_seconds": perf_counter() - started, "physical_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                              "one_cpu": True, "address_space_limit_bytes": 3 * 1024**3,
                              "sixteen_arms_at_J5_sampled_rate_seconds": 16 * cost, "sixteen_arms_at_costliest_archived_J_group_seconds": 16 * 117.03,
                              "usual_projection_uses_closed_J_rates_only": True},
              "implementation_sha256": {name: sha256(JOB.with_name(name).read_bytes()).hexdigest()
                                        for name in ("physical.py", "pricing.py", "job.py")}}
    (HERE / "scoring.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"M": j5["M"]["birth"], "R": j5["R"]["birth"], "first_irreversible": j5["use_stop"],
                      "positive_U": l80["mark"]["birth"], **report["measurement"]}, indent=2))


if __name__ == "__main__":
    main()
