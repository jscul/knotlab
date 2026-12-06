"""Check Q proposal laws with the sealed J donors, seeds, tapes and menus."""

from contextlib import redirect_stdout
from fractions import Fraction
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import random
import resource
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Q = "GROWN-RECURSION-20261205-001Q"
Q_PHYSICAL = ROOT / "experiments" / Q / f"{Q}-E001_weighting" / "physical.py"
J_SCIENCE = "a60f12fef512fb645a2182d53ef657e3d030c4ff"
spec = spec_from_file_location("q_physical_calibration", Q_PHYSICAL)
physical = module_from_spec(spec)
spec.loader.exec_module(physical)


def archived(group, filename):
    path = Path("artifacts") / physical.J_FAMILY / "streams" / f"group-{group}" / filename
    data = physical.sealed(J_SCIENCE, path)
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def replay(base, tape, mixture):
    """Reconstruct the pair and third with a stock RNG and explicit branch indices."""
    rng = random.Random(tape["seed"])
    knots, width, births, coin, newest_draws = set(base), 27, 0, 0, 0
    first_upper = None
    for number, row in enumerate(tape["raw"], 1):
        draw, age, pair, third, word, verdict, reason = row
        pool = sorted({pair for law in knots for pair in combinations(law, 2)})
        if mixture and width > 27:
            coin += 1
            if rng.random() < .5:
                newest_draws += 1
                pool = [choice for choice in pool if width-1 in choice]
        expected = pool[rng.randrange(len(pool))]
        t = rng.randrange(width) if rng.random() < .9 else width
        assert number == draw and age == births + 1 and list(expected) == pair and t == third
        assert tuple(sorted((*expected, t))) == tuple(word)
        repeat = t in expected or tuple(word) in knots
        assert (verdict == "repeat") == repeat and (reason is None) == repeat
        if verdict == "accepted":
            knots.add(tuple(word))
            births += 1
            if t == width:
                if first_upper is None:
                    first_upper = draw
                width += 1
    RNG = physical.registered().digest(rng.getstate())
    assert RNG == tape["checkpoint"]["rng_state_sha256"] and births == tape["terminal_birth"]
    return {"raw_rows": len(tape["raw"]), "births": births, "first_raw_introducing_upper": first_upper,
            "component_rng_calls": coin, "newest_component_draws": newest_draws, "terminal_proposal_rng_sha256": RNG}


def uniform_case(base, group):
    engine = physical.registered()
    saved = [archived(group, f"{phase}.json") for phase in ("M", "R", "use")]
    keys = ("raw", "refusals", "accepted_events", "checkpoint", "births", "stage_sha256", "raw_sha256", "decision")
    parent, receipts = None, []
    for target in saved:
        def observe(age, law, stage, *, offer):
            assert offer == target["accepted_events"][age-1]
            return target["decision"] if age == target["terminal_birth"] else None

        started = perf_counter()
        live = physical.stream("uniform", base, target["seed"], target["requested_absolute_cap"], observe, previous=parent)
        assert all(engine.digest(live[k]) == engine.digest(target[k]) for k in keys), (group, target["phase"])
        receipts.append({"phase": target["phase"], "seconds": perf_counter() - started, **replay(base, live, False)})
        parent = live
    return receipts


def weighted_case(base, group):
    engine = physical.registered()
    original = archived(group, "use.json")
    seed = original["seed"]

    def checkpoint(age, law, stage, *, offer):
        return {"phase": "archived_weighted_boundary", "birth": 12} if age == 12 else None

    started = perf_counter()
    prefix = physical.stream("newest_pair", base, seed, 64, checkpoint)
    first = perf_counter() - started
    assert prefix["terminal_birth"] == 12 and prefix["decision"]["birth"] == 12
    continued = physical.stream("newest_pair", base, seed, 64, lambda *_, **__: None, previous=prefix)
    continued_time = perf_counter() - started - first
    uninterrupted = physical.stream("newest_pair", base, seed, 64, lambda *_, **__: None)
    control_time = perf_counter() - started - first - continued_time
    keys = ("raw", "refusals", "accepted_events", "checkpoint", "births", "stage_sha256", "raw_sha256")
    assert all(engine.digest(continued[k]) == engine.digest(uninterrupted[k]) for k in keys)
    proof = replay(base, continued, True)
    first_upper = proof["first_raw_introducing_upper"]
    assert first_upper and continued["raw"][:first_upper] == original["raw"][:first_upper]
    assert continued["raw"] != original["raw"][:len(continued["raw"])]
    assert physical.incident_pairs(physical.pair_context(base)[0]) == (None, ())
    return {"comparison": "same archived J label used to exercise both kernels", "prefix_seconds": first,
            "extension_seconds": continued_time, "uninterrupted_seconds": control_time, **proof}


def fraction_parts(value):
    return [value.numerator, value.denominator]


def price(group, base, phase):
    archive = archived(group, f"{phase}-menus.json.gz")
    raw_tape = archived(group, f"{phase}.json")
    births = tuple(map(tuple, raw_tape["births"]))
    uniform, newest, uniform_raw, newest_raw = Fraction(), Fraction(), Fraction(), Fraction()
    stages, nonempty, positive_incident, examples = 0, 0, 0, []
    first = perf_counter()
    raw_multiplicity = {}
    for link in archive["raw_to_menu"]:
        serial = link["menu_serial"]
        raw_multiplicity[serial] = raw_multiplicity.get(serial, 0) + 1
    for entry in archive["menus"]:
        age, serial, menu = entry["next_birth"]-1, entry["serial"], entry["menu"]
        stage = base + births[:age]
        all_pairs = set(pair for law in stage for pair in combinations(law, 2))
        width = max(v for law in stage for v in law) + 1
        latest = width-1 if width > 27 else None
        incident = {pair for pair in all_pairs if latest in pair}
        choices = {(tuple(row["payer"]), row["third"]) for row in menu["qualified"]}
        assert len(choices) == len(menu["qualified"]) and all(pair in all_pairs and third < width for pair, third in choices)
        assert latest is None or incident
        a = Fraction(9 * len(choices), 10 * width * len(all_pairs))
        touches = sum(pair in incident for pair, third in choices)
        b = a if latest is None else a / 2 + Fraction(9 * touches, 20 * width * len(incident))
        assert a == Fraction(*menu["exact_raw_mass"])
        if choices:
            # The independent tally above also verifies the public pair pricing.
            actual = sum((Fraction(9, 10*width) * physical.pair_probability("newest_pair", pair, stage) for pair, _ in choices), Fraction())
            assert actual == b
            for kind, condition in (("increase", b > a), ("decrease", b < a)):
                if condition and not any(row["kind"] == kind for row in examples):
                    examples.append({"kind": kind, "next_birth": age+1, "newest_name": latest,
                                     "held": len(all_pairs), "incident": len(incident), "qualified": len(choices),
                                     "qualified_incident": touches, "uniform": fraction_parts(a), "newest": fraction_parts(b)})
        stages += 1
        nonempty += bool(choices)
        positive_incident += touches > 0
        uniform, newest = uniform+a, newest+b
        uniform_raw += a * raw_multiplicity[serial]
        newest_raw += b * raw_multiplicity[serial]
    return {"stages": stages, "nonempty": nonempty, "with_incident_offer": positive_incident,
            "sum_uniform": fraction_parts(uniform), "sum_newest": fraction_parts(newest),
            "sum_uniform_by_raw": fraction_parts(uniform_raw), "sum_newest_by_raw": fraction_parts(newest_raw),
            "examples": examples, "pricing_seconds": perf_counter() - first}


def run():
    started = perf_counter()
    archive, refs = physical.archive_layers()
    j, _ = physical.j_layers()
    donor_path, roster = j[4]
    old = json.loads(physical.sealed(physical.J_DONORS, Path(donor_path)))
    engine = physical.registered()
    timer = perf_counter()
    with redirect_stdout(sys.stderr):
        regenerated = engine.donor_engine()._attempt(old["seed"])
    donor_seconds = perf_counter() - timer
    assert tuple(map(tuple, regenerated["record"]["thinned list"])) == roster
    compare = physical.compare_archive(roster)
    assert not compare["inequivalent"] and [check["path"] for check in compare["incidence_checks"] if check["isomorphic"]] == [donor_path]
    relabelled = tuple(tuple(sorted(26-v for v in law)) for law in roster)
    assert relabelled != roster and not physical.compare_archive(relabelled)["inequivalent"]
    artificial = physical.compare_archive(roster, (("synthetic earlier Q membership fixture", relabelled),))
    assert artificial["preceding_Q_donors"] == 1 and sum(c["isomorphic"] for c in artificial["incidence_checks"]) == 2

    results = {str(group): {"uniform_native": uniform_case(j[group][1], group),
                            "weighted_native": weighted_case(j[group][1], group),
                            "R": price(group, j[group][1], "R"), "use": price(group, j[group][1], "use")} for group in (4, 5)}
    return {"archived_science_seal": J_SCIENCE, "q_physical_sha256": sha256(Q_PHYSICAL.read_bytes()).hexdigest(),
            "archived_rosters": len(archive), "archived_references": len(refs), "archived_donor_regeneration_seconds": donor_seconds,
            "exact_archive_match": donor_path, "relabelled_archive_and_earlier_duplicate_verified": True,
            "closed_cases": results, "trial_seconds": perf_counter() - started,
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, "new_q_seeds_used": 0}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
