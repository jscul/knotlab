"""Price exact paying spellings under both registered laws on the same real prefix."""

from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
J = "GROWN-RECURSION-20261205-001J"
J_SEAL = "a60f12fef512fb645a2182d53ef657e3d030c4ff"
J_AREA = f"artifacts/{J}/{J}-E001_unselected"
J_REFEREE = "45388f5363377f927c01daf020ee10f8efb24a2a"
GROUPS = (4, 5)
BASELINE = "uniform"
FOCUS = "focus"
KERNELS = (BASELINE, FOCUS)
ORIGINAL_WIDTH = 27
sys.path.insert(0, str(ROOT / "research" / J / "independent"))

from inputs400 import digest, equal, require, sealed
from menu400 import payers_of, spelling, width


def receipt(path, entry, *, compressed=False):
    options = {"separators": (",", ":")} if compressed else {"indent": 2}
    raw = (json.dumps(entry, **options) + "\n").encode()
    payload = gzip.compress(raw, mtime=0) if compressed else raw
    (HERE / path).write_bytes(payload)
    return {"path": path, "sha256": sha256(payload).hexdigest()}


def ratio(x):
    return [x.numerator, x.denominator]


class Latest:
    """Track the latest accepted physical upper name across phase boundaries."""

    def __init__(self, base):
        require(width(base) == ORIGINAL_WIDTH and {v for k in base for v in k} == set(range(ORIGINAL_WIDTH)), "Initial layer changes the complete original word")
        self.stage = base
        self.latest = None
        self.age = 0
        self.birth = None

    def accept(self, law):
        n = width(self.stage)
        require(law not in self.stage and len(law) == 3 and tuple(sorted(set(law))) == law and max(law) <= n,
                "The payer focus clock can advance only through a new lawful-position triple")
        self.age += 1
        if max(law) == n:
            self.latest, self.birth = n, self.age
        self.stage += (law,)
        same = current_latest(self.stage)
        require(self.latest == same, "Latest real name did not track exactly the accepted fresh event across phase boundaries")


def current_latest(stage):
    n = width(stage)
    return n - 1 if n > ORIGINAL_WIDTH else None


def separate_price(total, incident, n, good, good_incident, active):
    require(total > 0 and n >= ORIGINAL_WIDTH and 0 <= good_incident <= good and 0 <= incident <= total
            and (not active or incident > 0), "The formula uses a missing payer population or negative count")
    factor = Fraction(9, 10 * n)
    ordinary = factor * Fraction(good, total)
    focused = (ordinary + factor * Fraction(good_incident, incident)) / 2 if active else ordinary
    return {BASELINE: ordinary, FOCUS: focused}


def price(stage, latest, qualified):
    proposal_payers = frozenset(payers_of(stage))
    n = width(stage)
    require(latest == current_latest(stage), "An older held name or private renaming replaced the latest real upper holder")
    incident = frozenset(p for p in proposal_payers if latest is not None and latest in p)
    options = sorted(spelling(a) for a in qualified)
    require(len(options) == len(set(options)), "One raw pair/third spelling is counted multiple times")
    active = latest is not None
    ordinary = Fraction(1, len(proposal_payers))
    counts = Counter()
    member_sum = {key: Fraction() for key in KERNELS}
    for law, pair, third in options:
        require(pair in proposal_payers and 0 <= third < n and third not in pair and tuple(sorted((*pair, third))) == law and law not in stage,
                "An absent, repeated or state-preserving fresh-third offer has been priced as a complete receiving witness")
        if pair in incident:
            counts["focus_eligible_spellings"] += 1
        old_price = Fraction(9, 10 * n) * ordinary
        new_price = (old_price + (Fraction(9, 10 * n * len(incident)) if pair in incident else Fraction())) / 2 if active else old_price
        member_sum[BASELINE] += old_price
        member_sum[FOCUS] += new_price
    combined = separate_price(len(proposal_payers), len(incident), n, len(options), counts["focus_eligible_spellings"], active)
    require(combined == member_sum, "Term-by-term and aggregated kernel prices disagree")
    if options and active:
        boost = counts["focus_eligible_spellings"] * len(proposal_payers) > len(options) * len(incident)
        require(boost == (combined[FOCUS] > combined[BASELINE]), "The stage's price change does not match its signed focus concentration")
    else:
        boost = False
    return {"source_stage_sha256": digest(stage), "width": n, "held_pairs": len(proposal_payers), "latest_real_upper": latest,
            "focus_pairs": len(incident), "qualifying_distinct_spellings": len(options), "qualifying_focus_spellings": counts["focus_eligible_spellings"],
            "qualifying_offer_sha256": digest(options), "both_kernel_raw_mass": {k: ratio(v) for k, v in combined.items()},
            "focus_increases_mass_at_fixed_stage": boost,
            "focus_decreases_mass_at_fixed_stage": combined[FOCUS] < combined[BASELINE]}


def raw_weight(verified, payer, third, kernel):
    require(kernel in KERNELS, "Unknown proposal law")
    p, n = verified["held_pairs"], verified["width"]
    require(0 <= third <= n and tuple(sorted(set(payer))) == tuple(payer), "A raw row changes its width or nominated paying pair")
    latest, incident = verified["latest_real_upper"], verified["focus_pairs"]
    quoted = Fraction(1, p)
    if kernel == FOCUS and latest is not None:
        quoted = (quoted + (Fraction(1, incident) if latest in payer else Fraction())) / 2
    return quoted * (Fraction(1, 10) if third == n else Fraction(9, 10 * n))


def missing_payers(stage, latest, comparisons):
    """Price selecting any missing payer, before syntax or choice of third."""
    held = frozenset(payers_of(stage))
    incident = frozenset(p for p in held if latest is not None and latest in p)
    unavailable = sorted(role for role, item in comparisons.items() if item.failure is not None)
    if unavailable:
        return {"defined": False, "already_closed_payments": unavailable}
    missing = set()
    by_role = {}
    for role, comparison in comparisons.items():
        local = payers_of(comparison.arm.paid)
        denied = sorted(pair for pair in held if comparison.arm.names(pair) not in local)
        by_role[role] = denied
        missing.update(denied)
    latest_missing = missing & incident
    uniform = Fraction(len(missing), len(held))
    focus = (uniform + Fraction(len(latest_missing), len(incident))) / 2 if incident else uniform
    return {"defined": True, "distinct_missing": len(missing), "missing_focus_pairs": len(latest_missing),
            "missing_pairs": sorted(missing), "missing_by_role": by_role,
            "payer_mass": {BASELINE: ratio(uniform), FOCUS: ratio(focus)}}


def exposures(rows, start, terminal, raw, *, accepted_only=False):
    if accepted_only:
        expected = tuple(range(start + 1, terminal + 1))
        equal(list(rows), expected, "one complete pre-offer menu for each reached postmark accepted position")
    attempts = [t for t in raw if start < t[1] <= terminal]
    totals = Counter()
    stage_sum = {key: Fraction() for key in KERNELS}
    raw_sum = {key: Fraction() for key in KERNELS}
    stage_draws = {}
    for age, quantities in rows.items():
        has = quantities["qualifying_distinct_spellings"] > 0
        totals.update(reached_stages=1, nonempty_stages=has, focal_eligible_stages=quantities["qualifying_focus_spellings"] > 0,
                      probability_boosted_stages=quantities["focus_increases_mass_at_fixed_stage"],
                      probability_reduced_stages=quantities["focus_decreases_mass_at_fixed_stage"])
        for k in KERNELS:
            stage_sum[k] += Fraction(*quantities["both_kernel_raw_mass"][k])
        stage_draws[age] = Counter()
    for row in attempts:
        draw, age, pair, third, law, verdict = row[:6]
        stage = rows[age]
        has = stage["qualifying_distinct_spellings"] > 0
        stage_draws[age].update(raw_draws=1, observed_repeats=verdict == "repeat", observed_rejections=verdict == "rejected")
        totals.update(reached_raw_draws=1, nonempty_stage_raw_draws=has, boost_stage_raw_draws=stage["focus_increases_mass_at_fixed_stage"],
                      reduced_stage_raw_draws=stage["focus_decreases_mass_at_fixed_stage"])
        for k in KERNELS:
            require(raw_weight(stage, pair, third, k) > 0, "One complete raw offer has zero weight under the stated proposal law")
            raw_sum[k] += Fraction(*stage["both_kernel_raw_mass"][k])
    return {"counts": dict(totals), "stage_kernel_mass_sums": {k: ratio(v) for k, v in stage_sum.items()},
            "raw_attempt_kernel_mass_sums": {k: ratio(v) for k, v in raw_sum.items()}, "per_stage_raw_count": stage_draws}


def archived_repricing(group):
    main = f"{J_AREA}/streams/group-{group}"
    root, _ = sealed(J_SEAL, f"{J_AREA}/donors/group-{group}.json")
    m, _ = sealed(J_SEAL, f"{main}/M.json")
    mark, _ = sealed(J_SEAL, f"{main}/R.json")
    uses, _ = sealed(J_SEAL, f"{main}/use.json")
    expected = {"R": (m["terminal_birth"], mark["terminal_birth"], mark),
                "use": (mark["terminal_birth"], uses["terminal_birth"], uses)}
    record = Latest(tuple(map(tuple, root["base"])))
    births = tuple(map(tuple, uses["births"]))
    starts = {}
    for law in births:
        starts[record.age + 1] = (record.stage, record.latest)
        record.accept(law)
    phases = {}
    for label, (start, terminal, body) in expected.items():
        doors, sha = sealed(J_SEAL, f"{main}/{label}-menus.json.gz")
        rows = {}
        for entry in doors["menus"]:
            age = entry["next_birth"]
            stage, latest = starts[age]
            read = price(stage, latest, entry["menu"]["qualified"])
            equal((read["source_stage_sha256"], read["both_kernel_raw_mass"][BASELINE]),
                  (entry["pre_stage_sha256"], entry["menu"]["exact_raw_mass"]), "archived uniform menu weights before recomputing the focused counterprice")
            rows[age] = read
        meters = exposures(rows, start, terminal, body["raw"], accepted_only=True)
        totals = doors["totals"]
        equal((meters["counts"]["reached_raw_draws"], meters["counts"]["nonempty_stage_raw_draws"], meters["raw_attempt_kernel_mass_sums"][BASELINE]),
              (totals["raw_offers"], totals["offers_at_opportunity"], totals["sum_exact_raw_mass_across_draws"]), "old uniform actual exposure on every priced raw attempt")
        phases[label] = {"original_receipt": sha, "start": start, "terminal": terminal, "complete_accepted_state_prices": rows, "exposure": meters}
    return {"group": group, "source_only_pilot": True, "unpriced_pre_M_attempts": len(m["raw"]), "phases": phases}


if __name__ == "__main__":
    t0 = perf_counter()
    examples = [archived_repricing(g) for g in GROUPS]
    out = {"J_reference_science": J_SEAL, "archived_only": True, "additional_random_draws": 0,
           "pilot_phases": examples, "seconds": round(perf_counter() - t0, 5)}
    print(receipt("menu_archived_kernel_calibration406.json.gz", out, compressed=True))
    for a in examples:
        print(a["group"], {k: {t: v for t, v in r["exposure"].items() if t != "per_stage_raw_count"} for k, r in a["phases"].items()})
