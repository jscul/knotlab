"""Independent finite-history checks for the sealed prospective holder."""

from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

from pysat.solvers import Cadical195, Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVED = ROOT / "research/FOUR-FROM-A-GROWN-LAYER-20261204-001/independent"
sys.path.insert(0, str(ARCHIVED))
import core as exact
import replay as prior
sys.path.pop(0)

SEED = 202612040600000
CONTINUATION_SEED = 202612040700000
MAX_CASES = 1000
HORIZON = 600
INPUTS = tuple(range(27))
MASK = (1 << len(INPUTS)) - 1
START_PATH = ROOT / "research/PAIR-GROW-20261203-001/out/h2_P6_r0_pair_s_k0_R20_1.json"
START_SHA = "ff6b0c5dd9c9243212b36334f589c06f2472e60db3eafce1d3ce85cd09bbd299"
START_ORDERED_SHA = "aca5be93ba4df62845baf6b89607a23fc5061a5020dd486095bc8736128af93b"


def source_sha(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def atomic_record(path, payload):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, indent=2) + "\n")
    temporary.replace(path)


def seed_one():
    if source_sha(START_PATH) != START_SHA:
        raise ValueError("The archived seed-one layer changed")
    result = exact.raw_knots(read(START_PATH)["rows"][0]["thinned list"])
    if len(result) != 32 or exact.stamp(result) != START_ORDERED_SHA or exact.names(result) != INPUTS:
        raise ValueError("The seed-one source no longer selects the registered raw layer")
    return result


def offer_support(stage, knot):
    present = set(exact.names(stage))
    held = exact.such_pairs(stage)
    if knot in stage or set(knot) - present not in (set(), {max(present) + 1}):
        raise ValueError("The proposed birth repeats a law or has the wrong fresh distinction")
    witnesses = sorted(held & set(combinations(knot, 2)))
    if not witnesses:
        raise ValueError("The proposed birth has no preceding held pair")
    return witnesses


def signed_twins(raw, stage, holder=None):
    a, b = (int(word, 16) if isinstance(word, str) else word for word in raw)
    width = max(exact.names(stage)) + 1
    change = a ^ b
    if (min(a, b) < 0 or max(a, b).bit_length() > width or change & MASK or not change
            or not exact.valid(a, stage) or not exact.valid(b, stage)
            or (holder is not None and not change & (1 << holder))):
        raise ValueError("A twin pair fails the fixed original inputs or its raw stage")
    return change


def first_determined(base, births, holder):
    first = next(i for i, k in enumerate(births, 1) if holder in k)
    if exact.reading_disagreement(base + births, INPUTS, holder) is not None:
        raise ValueError("A reported terminal reading has a common-input counterexample")
    lo, hi = first, len(births)
    while lo < hi:
        mid = (lo + hi) // 2
        if exact.reading_disagreement(base + births[:mid], INPUTS, holder) is None:
            hi = mid
        else:
            lo = mid + 1
    prefix = base + births[:lo - 1]
    join = births[lo - 1]
    if lo == first:
        # A fresh third can take either value when its already held pair is unequal.
        # The formula is independently queried even though this cuts off a false tie.
        paired = tuple(x for x in join if x != holder)
        with Glucose3(bootstrap_with=list(exact.nae(prefix))) as solver:
            if any(solver.solve(assumptions=exact.pins(paired, word)) for word in ("01", "10")):
                raise ValueError("An alleged determination at its fresh birth still admits both holder values")
        raise ValueError("The fresh pair contradicts the registered freedom of old pairs")
    earlier = exact.reading_disagreement(prefix, INPUTS, holder)
    if earlier is None or exact.reading_disagreement(prefix + (join,), INPUTS, holder) is not None:
        raise ValueError("A claimed first-determination age did not bracket the exact transition")
    if not set(join) <= set(exact.names(prefix)):
        raise ValueError("A birth on a new third preserves every preexisting state and cannot determine an old holder")
    signed_twins(earlier, prefix, holder)
    return {"holder": holder, "introduced": first, "determined_at": lo, "earlier_counterexample": earlier,
            "joining": join, "held_pairs": offer_support(prefix, join)}


def bank(stage, record, fixed):
    scope = exact.names(stage)
    if scope != tuple(range(record["names"])) or record["possible_single_valued_names"] != list(fixed):
        raise ValueError("The reported twin bank describes a different stage or coverage claim")
    changed = 0
    for pair in record["opposing_states_hex"]:
        changed |= signed_twins(pair, stage)
    fresh = scope[len(INPUTS):]
    if [x for x in fresh if not changed & (1 << x)] != list(fixed):
        raise ValueError("The raw twin bank does not cover precisely the undetermined names")
    return {"pairs": len(record["opposing_states_hex"]), "covered_names": len(fresh) - len(fixed), "known_fresh_names": len(fresh)}


def history(base, index, record):
    """Recompute the lexicographic event key regardless of any use-related fields."""
    if (record["case"] != f"h{index:04d}" or record["history_index"] != index or not 0 <= index < MAX_CASES
            or record["base_sha256"] != START_ORDERED_SHA or record["seed"] != SEED + index):
        raise ValueError("The scanned raw history differs from the frozen seed-index roster")
    births = exact.raw_knots(record["births"])
    fixed = record["tied_holders"]
    if (len(births) != record["accepted_births"] or not 1 <= len(births) <= HORIZON
            or (not fixed and len(births) != HORIZON) or fixed != sorted(set(fixed))):
        raise ValueError("An incomplete history cannot support an earlier-seed exclusion")
    gate = exact.gate_and_prefixes(base, births)
    stage = base + births
    if exact.stamp(births) != record["births_sha256"] or exact.stamp(stage) != record["stage_sha256"]:
        raise ValueError("The ranked roster is not the same collection or birth order described by its hashes")
    witnesses = bank(stage, record["terminal_exclusions"], fixed)
    boundaries = []
    previous = None
    if fixed:
        previous = bank(stage[:-1], record["just_before"], ())
        introduced = dict(record["holder_introduced"])
        states = [int(word, 16) for word in record["nonempty_complementary_states_hex"]]
        width = len(exact.names(stage))
        if (len(states) != 2 or min(states) < 0 or max(states).bit_length() > width
                or states[0] ^ states[1] != (1 << width) - 1
                or not all(exact.valid(state, stage) for state in states)):
            raise ValueError("The selected stage lacks its stated complementary, nonconstant witness")
        for holder in fixed:
            observed = first_determined(base, births, holder)
            if observed["introduced"] != introduced[holder] or observed["determined_at"] != len(births):
                raise ValueError("The observed first determination or the available candidate tie differs")
            boundaries.append(observed)
    return births, {"index": index, "case": record["case"], "raw_births_sha256": record["births_sha256"],
                    "terminal_twins": witnesses, "previous_prefix_twins": previous,
                    "first_boundary_candidates": boundaries, "gate": gate}


def projected_holder(stage, holder):
    """Enumerate just the original input and holder; no later-law constraints enter."""
    columns = INPUTS + (holder,)
    width = max(exact.names(stage)) + 1
    out = {}
    with Glucose3(bootstrap_with=list(exact.nae(stage))) as solver:
        while solver.solve():
            state = exact.model(solver, width)
            original = state & MASK
            sign = (state >> holder) & 1
            seen = out.setdefault(original, 0)
            if seen & (1 << sign) or not exact.valid(state, stage):
                raise ValueError("An independently blocked original-input projection repeated or was invalid")
            out[original] = seen | (1 << sign)
            solver.add_clause(tuple(-x for x in exact.pins(columns, exact.as_word(state, columns))))
    return out


def compare_domains(before, after):
    if not after.keys() <= before.keys():
        raise ValueError("Adding a law appears to create an original input")
    counts = [[0] * 4 for _ in range(4)]
    examples = {}
    for word, original in sorted(before.items()):
        stronger = after.get(word, 0)
        if stronger & ~original:
            raise ValueError("An added law appears to create a new holder value at a fixed original word")
        counts[original][stronger] += 1
        examples.setdefault(f"{original}->{stronger}", word)
    return {"before": len(before), "after": len(after), "pre_ambiguous": sum(counts[3]), "post_ambiguous": sum(r[3] for r in counts),
            "resolved_pre_ambiguous": counts[3][1] + counts[3][2], "lost_pre_ambiguous": counts[3][0],
            "lost_previously_unique": counts[1][0] + counts[2][0], "counts_pre_to_post_by_output_mask": counts,
            "example_original_masks": examples, "before_projection_sha256": exact.stamp(sorted(before.items())),
            "after_projection_sha256": exact.stamp(sorted(after.items()))}


def local_words(stage, holder, joining):
    """Recompute all possible joined word pairs with opposite holder values."""
    width = max(exact.names(stage)) + 1

    def shadow(x):
        return x if x in INPUTS else x + width

    copies = tuple(tuple(shadow(x) for x in k) for k in stage)
    cnf = list(exact.nae(stage + copies)) + [(-holder - 1,), (shadow(holder) + 1,)]
    seen = []
    with Cadical195(bootstrap_with=cnf) as solver:
        for left, right in product(exact.ALL3, repeat=2):
            assertions = exact.pins(joining, left) + exact.pins(tuple(shadow(x) for x in joining), right)
            if not solver.solve(assumptions=assertions):
                continue
            model = {lit - 1 for lit in solver.get_model() if lit > 0}
            a = sum(1 << x for x in range(width) if x in model)
            b = sum(1 << x for x in range(width) if shadow(x) in model)
            signed_twins((a, b), stage, holder)
            if ((exact.as_word(a, (holder,)), exact.as_word(b, (holder,))) != ("0", "1")
                    or (exact.as_word(a, joining), exact.as_word(b, joining)) != (left, right)):
                raise ValueError("An independently completed joined-word pair violates its orientation")
            seen.append({"left": left, "right": right, "passing_holder_values": [i for i, w in enumerate((left, right)) if w in exact.NAE3],
                         "witness": [hex(a), hex(b)]})
    return seen


def continuation_from(base, prefix_births, holder, suffix, record):
    if (record["continuation_seed"] != CONTINUATION_SEED or record["continuation_horizon"] != HORIZON
            or record["observed_followup_births"] != len(suffix) or not 1 <= len(suffix) <= HORIZON
            or record["weighting"] != "held pair" or record["old_third_probability"] != 0.9 or record["read_every"] != 1):
        raise ValueError("The continuation does not use the frozen stopping horizon and single independent stream")
    inherited = base + prefix_births
    gate = exact.gate_and_prefixes(base, prefix_births + suffix)
    draws = prior.draw_stream(CONTINUATION_SEED, inherited, suffix, record["registered_counts"])
    first = next((i for i, knot in enumerate(suffix, 1) if holder in knot), None)
    if first is None:
        if len(suffix) != HORIZON or record["use"] is not None or record["using_knot"] is not None:
            raise ValueError("No-use outcome was assigned before the registered stopping limit")
        return {"status": "no later use within the suffix", "gates": gate, "draw_counts": draws, "suffix_births": len(suffix)}
    before = inherited + suffix[:first - 1]
    join = suffix[first - 1]
    if first != len(suffix) or record["use"] != len(prefix_births) + first or tuple(record["using_knot"]) != join:
        raise ValueError("The continuation did not stop at the first accepted incidence of the selected holder")
    if exact.reading_disagreement(before, INPUTS, holder) is not None:
        raise ValueError("The selected first-use holder is no longer a reading")
    return {"status": "first later use verified", "suffix_birth": first, "absolute_birth": len(prefix_births) + first,
            "join": join, "pre_use_sha256": exact.stamp(before), "pre_use_owned_pair": offer_support(before, join),
            "gates": gate, "draw_counts": draws, "suffix_births": len(suffix)}
