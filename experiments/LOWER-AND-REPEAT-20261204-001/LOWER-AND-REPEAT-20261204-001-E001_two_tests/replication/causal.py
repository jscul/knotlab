"""Exact opposing-requirement checks for one recorded sign-losing birth."""

from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[4]
FIXTURE = ROOT / (
    "artifacts/FREE-FIX-JOINT-126-20261204-001/"
    "FREE-FIX-JOINT-126-20261204-001-E001_first_resolution/stream/history.json"
)
FIXTURE_SHA256 = "516dfaaefa8629046db10d809c5076f44525cab2aa6c56de35f644288ffd7da4"
ORIGINAL = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINAL)) - 1


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def knot(row):
    values = tuple(row)
    require(len(values) == 3 and all(type(x) is int and x >= 0 for x in values) and len(set(values)) == 3,
            f"Invalid three-distinction law {values!r}")
    return tuple(sorted(values))


def chronological(base, births, holder):
    start, grown = tuple(map(knot, base)), tuple(map(knot, births))
    held = {name for law in start for name in law}
    require(held == set(ORIGINAL) and len(set(start)) == len(start) and grown,
            "Expected original starting laws and at least one later birth")
    pairs = {pair for law in start for pair in combinations(law, 2)}
    written = set(start)
    for step, law in enumerate(grown, 1):
        fresh = set(law) - held
        require(law not in written and (not fresh or fresh == {len(held)})
                and any(pair in pairs for pair in combinations(law, 2)),
                f"Birth {step} is not an unwritten supported held-pair offer")
        if step == len(grown):
            require(type(holder) is int and holder not in ORIGINAL and holder in held,
                    "The holder must already be held before the last birth")
        held.update(law)
        pairs.update(combinations(law, 2))
        written.add(law)
    return start, grown, len(held)


def signed_pins(names, bits):
    return [name + 1 if bit == "1" else -name - 1 for name, bit in zip(names, bits)]


def at_word(state, names):
    return "".join(str((state >> name) & 1) for name in names)


def input_hex(state):
    return f"0x{state:07x}"


def signed_key(target, sign):
    return f"{input_hex(target)}:{sign}"


class Reader:
    """Guard only the trigger and the earlier knots in the census."""

    def __init__(self, base, births, width, guarded):
        self.width = width
        self.guards = {step: width + 1 + i for i, step in enumerate(guarded)}
        self.law_masks = []
        self.queries = 0
        cnf = []
        for step, law in [*((0, law) for law in base), *enumerate(births, 1)]:
            raw = [x + 1 for x in law]
            gate = [-self.guards[step]] if step in self.guards else []
            cnf.extend((gate + raw, gate + [-v for v in raw]))
            self.law_masks.append((step, sum(1 << name for name in law)))
        self.solver = Minisat22(bootstrap_with=cnf)

    def close(self):
        self.solver.delete()

    def project(self, target, holder, names, removed, sign=None):
        fixed = signed_pins(ORIGINAL, at_word(target, ORIGINAL))
        if sign is not None:
            fixed += signed_pins((holder,), str(sign))
        active = [(-selector if step in removed else selector) for step, selector in self.guards.items()]
        models = {}
        mask = 0
        for code, bits in enumerate(product("01", repeat=len(names))):
            word = "".join(bits)
            self.queries += 1
            if not self.solver.solve(assumptions=active + fixed + signed_pins(names, word)):
                continue
            raw = [lit for lit in self.solver.get_model() if 0 < abs(lit) <= self.width]
            require(len({abs(lit) for lit in raw}) == self.width, "A deletion state omits a terminal name")
            value = sum(1 << (lit - 1) for lit in raw if lit > 0)
            require(value & ORIGINAL_MASK == target and (sign is None or (value >> holder) & 1 == sign)
                    and at_word(value, names) == word
                    and all(step in removed or (value & law) not in (0, law) for step, law in self.law_masks),
                    f"Invalid raw model on {input_hex(target)}, removed births {sorted(removed)}")
            models[word] = hex(value)
            mask |= 1 << code
        return {"mask": mask, "words": list(models), "states_hex": models}


def complement_mask(mask, width):
    return sum(1 << (((1 << width) - 1) ^ code) for code in range(1 << width) if mask & (1 << code))


def signed_test(reader, target, holder, sign, earlier, trigger, shared, old_pair, new_pair):
    removed = {earlier, trigger}
    shared_values = {
        "neither": reader.project(target, holder, (shared,), removed, sign),
        "older_only": reader.project(target, holder, (shared,), {trigger}, sign),
        "newer_only": reader.project(target, holder, (shared,), {earlier}, sign),
        "both": reader.project(target, holder, (shared,), set(), sign),
    }
    older_pair = reader.project(target, holder, old_pair, removed, sign)
    newer_pair = reader.project(target, holder, new_pair, removed, sign)
    q = {roster: projection["mask"] for roster, projection in shared_values.items()}
    require(q["older_only"] and q["both"] == 0, "The roster recheck disagrees that the sign was newly lost")
    opposite = False
    if (q["neither"] == 3 and older_pair["mask"] in (1, 8) and newer_pair["mask"] in (1, 8)
            and older_pair["mask"] != newer_pair["mask"]):
        older_required = 1 - int(older_pair["words"][0][0])
        newer_required = 1 - int(newer_pair["words"][0][0])
        opposite = q["older_only"] == 1 << older_required and q["newer_only"] == 1 << newer_required
    return {
        "shared_values_by_roster": shared_values,
        "older_partners_without_either": older_pair, "newer_partners_without_either": newer_pair,
        "opposing_requirements": opposite, "restored_by_earlier_deletion": bool(q["newer_only"]),
        "weaker_single_deletion": bool(q["newer_only"]) and not opposite,
    }


def check_complement(left, right):
    for roster, outcome in left["shared_values_by_roster"].items():
        require(complement_mask(outcome["mask"], 1) == right["shared_values_by_roster"][roster]["mask"],
                f"Shared-name values disagree under complement in {roster}")
    for key in ("older_partners_without_either", "newer_partners_without_either"):
        require(complement_mask(left[key]["mask"], 2) == right[key]["mask"],
                f"Partner words disagree under complement in {key}")
    for key in ("opposing_requirements", "restored_by_earlier_deletion", "weaker_single_deletion"):
        require(left[key] == right[key], f"Complementary signs disagree on {key}")


def analyze(base, births, holder, targets):
    """Return the exact chronological census through the supplied terminal birth."""
    started = perf_counter()
    originals = tuple(int(value, 16) if isinstance(value, str) else value for value in targets)
    require(len(originals) == 2 and all(type(value) is int and 0 <= value <= ORIGINAL_MASK for value in originals)
            and originals[0] ^ originals[1] == ORIGINAL_MASK, "Expected two complementary complete original inputs")
    start, grown, width = chronological(base, births, holder)
    trigger = len(grown)
    trigger_law = grown[-1]
    trigger_names = set(trigger_law)
    candidates = [(step, law, tuple(trigger_names.intersection(law)))
                  for step, law in enumerate(grown[:-1], 1)]
    candidates = [(step, law, shared[0]) for step, law, shared in candidates if len(shared) == 1]
    guarded = [step for step, _, _ in candidates] + [trigger]
    reader = Reader(start, grown, width, guarded)
    try:
        changes = [{"input_hex": input_hex(target),
                    "before": reader.project(target, holder, (holder,), {trigger}),
                    "after": reader.project(target, holder, (holder,), set())}
                   for target in originals]
        require(all(row["before"]["mask"] == 3 for row in changes), "An input or sign was already lost before this birth")
        require(complement_mask(changes[0]["after"]["mask"], 1) == changes[1]["after"]["mask"],
                "Complementary original inputs disagree on the post-birth holder signs")
        lost = [(target, sign) for target, row in zip(originals, changes) for sign in (0, 1)
                if not (row["after"]["mask"] & (1 << sign))]
        outcome = {0: "no_change", 2: "resolved", 4: "input_erasure"}[len(lost)]
        pairs = [(signed_key(target, sign), signed_key(target ^ ORIGINAL_MASK, 1 - sign))
                 for target, sign in lost if target == originals[0]]

        rows = []
        for old_step, old_law, shared in candidates if lost else ():
            old_pair = tuple(x for x in old_law if x != shared)
            new_pair = tuple(x for x in trigger_law if x != shared)
            signed = {signed_key(target, sign): signed_test(reader, target, holder, sign, old_step, trigger,
                                                            shared, old_pair, new_pair)
                      for target, sign in lost}
            for left, right in pairs:
                check_complement(signed[left], signed[right])
            omits_holder = holder not in old_law and holder not in trigger_law
            paired = [left for left, right in pairs if signed[left]["opposing_requirements"]
                      and signed[right]["opposing_requirements"]]
            rows.append({
                "earlier_birth": old_step, "earlier_knot": old_law, "shared_name": shared,
                "older_partners": old_pair, "newer_partners": new_pair, "omits_holder_from_both": omits_holder,
                "by_excluded_sign": signed, "complementary_opposing_requirements": paired,
                "opposes_on_every_lost_sign": len(paired) == len(pairs),
                "strict_omitting_holder_on_every_lost_sign": omits_holder and len(paired) == len(pairs),
                "restores_every_lost_sign_by_earlier_deletion": all(
                    row["restored_by_earlier_deletion"] for row in signed.values()),
            })
    finally:
        reader.close()

    joint = [row for row in rows if row["strict_omitting_holder_on_every_lost_sign"]]
    return {
        "holder": holder, "trigger_birth": trigger, "trigger_knot": trigger_law,
        "stage_sha256": digest(start + grown), "terminal_name_count": width,
        "outcome": outcome, "first_change_verified": bool(lost),
        "target_inputs": changes, "complementary_excluded_signs": pairs,
        "counts": {
            "recorded_pair_offers_checked": len(grown), "earlier_grown_knots": len(grown) - 1,
            "sharing_exactly_one": len(candidates), "earlier_knots_with_deletion_tests": len(rows),
            "excluded_signs": len(lost), "signed_candidate_tests": len(lost) * len(rows),
            "opposed_on_every_lost_sign": sum(row["opposes_on_every_lost_sign"] for row in rows),
            "strict_omitting_holder_on_every_lost_sign": len(joint),
            "single_earlier_deletion_restores_every_lost_sign": sum(
                row["restores_every_lost_sign_by_earlier_deletion"] for row in rows),
            "weaker_signed_single_deletions": sum(
                sign["weaker_single_deletion"] for row in rows for sign in row["by_excluded_sign"].values()),
            "sat_queries": reader.queries,
        },
        "strict_shared_antecedents": [{"earlier_birth": row["earlier_birth"], "shared_name": row["shared_name"]}
                                      for row in joint],
        "candidates": rows,
        "mask_rule": "Bit i records the ith ascending word. Hex states include all terminal distinctions.",
        "deletion_state_semantics": "A name absent from the retained laws remains a free terminal state variable.",
        "seconds": round(perf_counter() - started, 6),
    }


def calibrate():
    raw = FIXTURE.read_bytes()
    require(sha256(raw).hexdigest() == FIXTURE_SHA256, "The old 2035 history has changed")
    archive = json.loads(raw)
    result = analyze(archive["base"], archive["births"], archive["holder"], archive["targets"])
    require(result["stage_sha256"] == archive["stage_sha256"] and result["trigger_birth"] == 2035
            and result["trigger_knot"] == (39, 79, 777) and result["outcome"] == "resolved"
            and [row["before"]["mask"] for row in result["target_inputs"]] == archive["target_masks_before"]
            and [row["after"]["mask"] for row in result["target_inputs"]] == archive["target_masks_after"]
            and {"earlier_birth": 1993, "shared_name": 777} in result["strict_shared_antecedents"],
            "The archived 2035 opposing requirements did not replay")
    row = next(row for row in result["candidates"] if row["earlier_birth"] == 1993)
    expectations = (("0x000affd:1", (3, 1, 2, 0), 8, 1), ("0x7ff5002:0", (3, 2, 1, 0), 1, 8))
    for key, shared, older, newer in expectations:
        actual = row["by_excluded_sign"][key]
        require(tuple(value["mask"] for value in actual["shared_values_by_roster"].values()) == shared
                and actual["older_partners_without_either"]["mask"] == older
                and actual["newer_partners_without_either"]["mask"] == newer, "Archived four-roster masks differ")
    return {key: result[key] for key in ("outcome", "trigger_birth", "counts", "strict_shared_antecedents", "seconds")}


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
