"""Reconstruct the fixed parent and evaluate literal visible words and omissions."""

from itertools import combinations, product
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EARLIER_CODE = ROOT/"research/REUSE-QUARTET-25-20261205-001/independent"
sys.path.insert(0, str(EARLIER_CODE))
from gate_census import ExactGate, enumerate_offers, held, mask, obeys, require, word
from readings import FLIP, Project
from replay import digest, git_bytes, input_archive as birth24_archive, read_at
sys.path.pop(0)


B24_DESIGN = "7ca515a217bc88a809a15cd9a5462d15188aebf3"
PARENT_SEAL = "ce573abb76ac5201f32819f10da67f024e2948a3"
PARENT_RESULT = "artifacts/INDIRECT-27-20261205-001/INDIRECT-27-20261205-001-E001_next_birth/result.json"
PARENT_SHA = "947a6de43d1b79f50b6d34006b7493853dddc33a0200cc30e45f14dee9a3fd25"
J, L = (5, 27, 30), (0, 10, 30)
HIDDEN = (27, 30)
ORIGINALS = frozenset(range(27))


def parent():
    base, older, actual, _, _ = birth24_archive(B24_DESIGN)
    previous = read_at(PARENT_SEAL, PARENT_RESULT, PARENT_SHA)
    given = tuple(map(tuple, previous["recorded_births"]))
    require(given == older + (J, L) and previous["last_rank"] == 4
            and previous["witness"]["knot"] == list(L) and previous["witness"]["payer"] == [0, 10],
            "The archived branch changed the earlier paid joining laws or its stopping offer")
    going = base + given
    require(len(base) == 32 and len(given) == 26 and len(going) == len(set(going)) == 58
            and digest(going) == "1b3003b78b1039d49dc1bf1f6366903b5b19fec084b8c2610caceca69328160b",
            "The nomination uses a different complete parent")
    return base, given, going


def menu(base, births):
    qualified = []
    all_offers = enumerate_offers(base, births)
    for record in all_offers:
        knot = record["knot"]
        if knot[2] == 27 and set(knot[:2]) <= ORIGINALS:
            a, b = knot[:2]
            qualified.append({**record, "full_old_menu_rank": record["rank"], "rank": len(qualified) + 1,
                              "axes": tuple(sorted({0, 5, 10, a, b}))})
    require([row["knot"] for row in qualified] == sorted({row["knot"] for row in qualified}), "A literal offer is repeated or placed out of order")
    return qualified


def table(stage, axes):
    values = tuple("".join(bits) for bits in product("01", repeat=len(axes)))
    with Project(stage) as sat:
        return sat.table(axes, values)


def canonical(values, width):
    return bool(values) and len(values) < 2**width and all(
        len({w[:i] + w[i + 1:] for w in values}) == 2**(width - 1) for i in range(width)
    )


def witness_info(state, visible, target, actual):
    require(state < 2**31 and state >= 0 and word(state, visible) == target
            and obeys(state, tuple(map(mask, actual))), "A claimed visible state fails its exact lineage")
    return {"complete_state_hex": hex(state), "visible_word": target, "hidden_word": word(state, HIDDEN)}


def unconditioned(before, offer, axes):
    first = table(before, axes)
    after = table(before + (offer,), axes)
    require(after.keys() <= first.keys(), "An appended law appears to add a visible word")
    loss = sorted(first.keys() - after.keys())
    require(not loss or len(axes) > 3, "A duly admitted offer removed a registered visible ternary word")
    return {"before_words": list(first), "after_words": list(after), "before_canonical": canonical(first, len(axes)),
            "after_canonical": canonical(after, len(axes)), "all_missing": loss,
            "representatives": [w for w in loss if w[0] == "0"]}


def restoring_view(stage, axes, representative, omitted):
    rows = {}
    with Project(stage) as solver:
        for value in (representative, representative.translate(FLIP)):
            state = solver.obtain(axes, value)
            if state is None:
                rows[value] = None
                continue
            require(not obeys(state, (mask(omitted),)), "A returned visible word has a completion still satisfying the deleted law")
            rows[value] = witness_info(state, axes, value, stage)
    require(len({v is not None for v in rows.values()}) == 1, "A static deletion loses global complementation")
    return rows


def actual_omissions(base, births, offer, axes, representative, always_lower=False):
    answers = {}
    all_laws = base + births
    require(births[-2:] == (J, L) and offer not in all_laws and set(axes) <= ORIGINALS,
            "The literal static intervention changes the declared history or measures a hidden name")
    omission_M = restoring_view(all_laws, axes, representative, offer)
    require(all(omission_M.values()), "The supposedly new loss was already absent before the offered law")
    answers["omit_M"] = {"knot": offer, "states": omission_M, "M_retained": False}
    for i in (25, 26):
        raw = base + births[:i - 1] + births[i:] + (offer,)
        removed = births[i - 1]
        answers[f"omit_{i}"] = {"knot": removed, "states": restoring_view(raw, axes, representative, removed),
                                "M_retained": True, "same_native_payers": paid_pairs(raw[:-1], offer)}
    earlier_releases = [i for i in (25, 26) if all(answers[f"omit_{i}"]["states"].values())]
    lower = []
    if earlier_releases or always_lower:
        for j, ignored in enumerate(base):
            cut = base[:j] + base[j + 1:] + births + (offer,)
            status = restoring_view(cut, axes, representative, ignored)
            lower.append({"starting_index": j, "knot": ignored, "states": status,
                          "same_native_payers": paid_pairs(cut[:-1], offer)})
    releasing = [r["starting_index"] for r in lower if all(r["states"].values())]
    require(len(earlier_releases) <= 1 or not releasing, "Both earlier births and a lower law cannot all be necessary on this visible word")
    return {"actual_law_omissions": answers, "earlier_releases": earlier_releases, "lower_cuts": lower,
            "releasing_starts": releasing, "physical_nominee": bool(earlier_releases and releasing)}


def paid_pairs(stage, law):
    return [{"held_pair": pair, "payers": [x for x in stage if set(pair) <= set(x)]}
            for pair in combinations(law, 2) if any(set(pair) <= set(old) for old in stage)]


def predecessor_fixture():
    base, births, through_26 = parent()
    axes = (0, 5, 10, 27)
    step = unconditioned(through_26[:-1], L, axes)
    require(step["after_canonical"] and len(step["after_words"]) == 14 and len(step["before_words"]) == 16,
            "The archived birth-26 comparison does not replay")
    return {"registered_syntax_offers": len(menu(base, births)), "prefix_sha256": digest(through_26),
            "established_unpinned_birth26_table": step, "predecessor_exact_gate": ExactGate(through_26).baseline}


def planted_fixture():
    """A toy visible loss genuinely needing a lower knot and birth 25."""
    lower = (5, 10, 11)
    prepares_30 = (0, 11, 30)
    offer = (1, 2, 27)
    visible = (0, 1, 2, 5, 10)
    before = (lower, prepares_30, J, L)
    lost = "00011"
    with Project(before + (offer,)) as post:
        require(post.obtain(visible, lost) is None, "The toy proposed law does not exclude its expected word")
    scenarios = {}
    for ignored in (offer, J, L, lower):
        stage = tuple(k for k in before + (offer,) if k != ignored)
        scenarios[str(ignored)] = restoring_view(stage, visible, lost, ignored)
    require(all(all(bits.values()) == (knot != str(L)) for knot, bits in scenarios.items()),
            "The planted positive does not distinguish the correct lower/earlier omissions")
    return {"omissions_on_abstract_planted_word": scenarios}


if __name__ == "__main__":
    import json
    print(json.dumps({"predecessor": predecessor_fixture(), "planted": planted_fixture()}, indent=2))
