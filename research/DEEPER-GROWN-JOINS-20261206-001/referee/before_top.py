"""Run the two fixed C prefixes with separate native and word checks."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from subprocess import check_output
import sys

from pysat.solvers import Cadical195


ROOT = Path(__file__).resolve().parents[3]
T_RESEARCH = "research/COMPOSE-GROWN-JOINS-20261206-001/referee"
sys.path.insert(0, str(ROOT / T_RESEARCH))
from replay import base_input, held, laws, replay
from paid_checks import matched_lower, matched_old
from top_replay import paid_earlier

DESIGN = "9c8750b2abd699c20e3e359d45b23eb792605d87"
CONTRACT = ("experiments/DEEPER-GROWN-JOINS-20261206-001C/"
            "DEEPER-GROWN-JOINS-20261206-001C-E001_grown_before_close/contract.json")
LOWER_INDICES = (5, 10, 3, 9)
SOURCE_INDICES = (3, 7)
INNER = (27, 28, 30, 31)
OUTPUTS = (29, 32)
G = 33
TAIL = (((27, 29), G, True), ((29, G), 32, False))
ANCHOR = (4, 12)


def git(seal, path):
    return check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)


def pins(names, word):
    return dict(zip(names, map(int, word), strict=True))


def flip(word):
    return word.translate(str.maketrans("01", "10"))


def projection(stage, axes, conditions=None, extra=()):
    encoded = [tuple((v + 1) * s for v in row) for row in stage for s in (1, -1)]
    fixed = tuple((v + 1) * (2*bit - 1) for v, bit in (conditions or {}).items())
    result = {}
    with Cadical195(bootstrap_with=encoded + list(extra)) as solver:
        for values in product((0, 1), repeat=len(axes)):
            units = fixed + tuple((v + 1) * (2*bit - 1) for v, bit in zip(axes, values, strict=True))
            if not solver.solve(assumptions=units):
                continue
            state = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
            assert all((state >> (abs(v) - 1) & 1) == (v > 0) for v in units)
            assert all(0 < sum(state >> name & 1 for name in row) < 3 for row in stage)
            result["".join(map(str, values))] = hex(state)
    return result


def parent_relation(base, steps, axes):
    before = projection(base + laws(steps[:-1]), axes)
    after = projection(base + laws(steps), axes)
    lost = set(before) - set(after)
    assert len(before) == 32 and lost == {"00110", "11001"}
    proper = [len({w[:i]+w[i+1:] for w in after}) for i in range(len(axes))]
    assert proper == [16] * 5
    forbidden = [tuple((v + 1) * (1 - 2*bit) for v, bit in pins(axes, word).items()) for word in sorted(lost)]
    return {"axes": axes, "lost": sorted(lost), "proper_counts": proper, "reimposed_clauses": forbidden}


def history_receipt(result):
    return {"births": len(result), "last": result[-1],
            "maximum_ternary_checks": max(row["exact_ternary_projections"] for row in result)}


def matched_summary(row):
    projected = row.get("decoded_tables", row.get("actual_public_tables"))
    return {key: v for key, v in row.items() if key in ("anchor", "true_lower_payer", "true_lower_third") } | {
        "true": history_receipt(row["true"]), "fresh": history_receipt(row["neutral"]), "measured_tables": projected}


def case(old, base, atlas, original):
    first = tuple((tuple(pair), third, new) for pair, third, new in old["all_nine_offers"][:8])
    steps = first + TAIL
    axes = tuple(old["six_or_seven_measured_names"]) + (G,)
    part_axes = ((0, 11, 3, 7, 29), (2, 11, 5, atlas, 32))
    relations = [parent_relation(base, first[:4], part_axes[0]), parent_relation(base, first[4:], part_axes[1])]
    right_isolate = tuple((tuple(v-3 if v >= 30 else v for v in paying),
                           third-3 if third >= 30 else third, new) for paying, third, new in first[4:])
    isolated = [history_receipt(replay(base, first[:4])), history_receipt(replay(base, right_isolate))]
    stages = [("intact", None, base, steps)]
    stages.extend(("omit_source", side, base, steps[:index] + steps[index+1:])
                  for side, index in enumerate(SOURCE_INDICES))
    stages.extend(("omit_lower", side, base[:index] + base[index+1:], steps)
                  for side, index in enumerate(LOWER_INDICES))
    before, after = (base + laws(steps[:-1]), base + laws(steps))
    pre_words = list(projection(before, axes))
    post_words = list(projection(after, axes))
    loss = "000" + "1" * (len(axes)-3)
    assert len(pre_words) == 2**len(axes) and set(pre_words) - set(post_words) == {loss, flip(loss)}
    proper = [len({w[:i]+w[i+1:] for w in post_words}) for i in range(len(axes))]
    assert all(size == 2**(len(axes)-1) for size in proper)

    seen_signs, comparisons = [], []
    for bit, measured in ((1, loss), (0, flip(loss))):
        word = pins(axes, measured)
        complete_U = original if bit else original ^ ((1 << 27)-1)
        complete = {v: complete_U >> v & 1 for v in range(27)}
        assert all(complete[v] == value for v, value in word.items() if v < 27)
        reads = (G, 27, 29, 32)
        at_U = [projection(stage, reads, complete) for stage in (before, after)]
        intact_loss = f"{bit}{1-bit}{bit}{bit}"
        survivor = f"{1-bit}{1-bit}{bit}{bit}"
        assert set(at_U[0]) == {intact_loss, survivor} and set(at_U[1]) == {survivor}
        neighbors = sorted(next(v for v in pair if v != G) for pair in held(after) if G in pair)
        model = int(at_U[1][survivor], 16)
        neighbor_values = {v: model >> v & 1 for v in neighbors}
        assert neighbors == [27, 29, 32] and [v for v in neighbors if neighbor_values[v] == 1-bit] == [27]
        seen_signs.append({"lost_word": measured, "complete_original_hex": hex(complete_U), "measured_U_model_axes": reads,
                           "before_models_at_U": at_U[0], "after_models_at_U": at_U[1],
                           "neighbor_values_at_survivor": neighbor_values, "only_same_sign_held_pair": (27, G)})
        for role, index, lower, sequence in stages:
            if role == "intact":
                assert not projection(after, OUTPUTS, word)
                continue
            side = index if role == "omit_source" else index // 2
            repaired = lower + laws(sequence)
            repaired_word = (f"{1-bit}{bit}", f"{bit}{1-bit}")[side]
            fixed = word | complete if role == "omit_source" else word
            physical = projection(repaired, INNER + OUTPUTS, fixed)
            expected_inner = "".join(str(bit if role == "omit_lower" and i == index else 1-bit) for i in range(4))
            assert set(physical) == {expected_inner + repaired_word}, (role, index, physical)
            full_witness = next(iter(physical.values()))
            if role == "omit_lower":
                cut = base[LOWER_INDICES[index]]
                assert len({int(full_witness, 16) >> v & 1 for v in cut}) == 1
            own = projection(repaired, OUTPUTS, word, relations[side]["reimposed_clauses"])
            crossed = projection(repaired, OUTPUTS, word, relations[1-side]["reimposed_clauses"])
            assert not own and set(crossed) == {repaired_word}
            comparisons.append({"omitted_type": role, "index_within_type": index, "word": measured,
                                "physical_axes": INNER + OUTPUTS, "physical_repair_models": physical,
                                "reimposing_own_parent": own, "reimposing_crossed_parent": crossed})

    retained = [history_receipt(replay(origin, sequence)) for _, _, origin, sequence in stages]
    prefixes = [origin + laws(sequence[:-1]) for _, _, origin, sequence in stages]
    excluded = set(axes) | {18, 19, 21, 22}
    final = matched_old(prefixes, steps[-1], excluded, ANCHOR, True, axes)
    earlier = [paid_earlier(base, steps, i, excluded, ANCHOR, axes) for i in SOURCE_INDICES]
    original_cuts = [matched_lower(base, i, steps, excluded, ANCHOR, True, axes) for i in LOWER_INDICES]
    assert final["paid"] and all(earlier) and all(row["paid"] for row in original_cuts)
    return {"first_eight_archived_steps": first, "new_last_two": TAIL, "axes": axes,
            "complete_before_words": pre_words, "complete_after_words": post_words,
            "maximal_proper_projection_counts": proper, "lost_words": [loss, flip(loss)],
            "parent_relations": relations, "isolated_native_histories": isolated, "real_native_histories": retained,
            "same_U_and_paying_neighbor": seen_signs, "signed_cuts_and_parent_reimposition": comparisons,
            "common_original_anchor": ANCHOR, "matched_final": list(map(matched_summary, final["arms"])),
            "matched_source_cuts": list(map(matched_summary, earlier)), "matched_lower_cuts": list(map(matched_summary, original_cuts))}


def run():
    specification = json.loads(git(DESIGN, CONTRACT))
    base = base_input()
    results = {}
    for label, right_last, U in (("seven", 8, 0x5ec03ba), ("six", 7, 0x5ee02ba)):
        path = f"{T_RESEARCH}/top_{label}.json"
        raw = git(specification["input_revision"], path)
        actual = sha256(raw).hexdigest()
        assert actual == specification["input_sha256"][path]
        results[label] = {"source_sha256": actual, **case(json.loads(raw), base, right_last, U)}
    return {"frozen_design": DESIGN, "prior_evidence": specification["input_revision"], "cases": results, "new_growth_draws": 0}


if __name__ == "__main__":
    print(json.dumps(run(), separators=(",", ":")))
