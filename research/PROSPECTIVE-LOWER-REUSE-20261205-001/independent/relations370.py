"""Exact signed projections for a prospectively selected source and later use."""

from itertools import product
from pathlib import Path
import sys

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAST_READER = ROOT / "research/REUSE-QUARTET-25-20261205-001/independent"
sys.path.insert(0, str(PAST_READER))
from gate_census import clauses, held, mask, obeys, require, word
from readings import FLIP, Project
from replay import digest, git_bytes, read_at
sys.path.pop(0)


def alphabet(width):
    return tuple("".join(p) for p in product("01", repeat=width))


def shape(allowed, width):
    return {"whole_constrained": len(allowed) < 1 << width, "nonempty": bool(allowed),
            "all_single_erasures_free": all(len({w[:i] + w[i + 1:] for w in allowed}) == 1 << (width - 1)
                                             for i in range(width))}


def stages(raw, born, axes):
    require(len(set(axes)) == len(axes) and set(axes) <= {v for law in raw for v in law},
            "A proposed source reads a duplicated identity or one not yet held")
    values = alphabet(len(axes))
    with Project(raw) as before, Project(raw + (born,)) as after:
        start = list(before.table(axes, values))
        end = list(after.table(axes, values))
    require(set(end) <= set(start), "Appending a knot supplies a new word on already held identities")
    disappeared = sorted(set(start) - set(end))
    require(sorted(w.translate(FLIP) for w in disappeared) == disappeared,
            "An unconditioned loss failed global complementation")
    return {"before": start, "after": end, "newly_lost": disappeared,
            "before_shape": shape(start, len(axes)), "after_shape": shape(end, len(axes))}


def blocked(axes, words):
    return tuple(tuple(-v for v in held(axes, w)) for w in words)


def literal_state(state, roster, axis, reading, erased=None):
    require(state is not None and word(state, axis) == reading and obeys(state, tuple(map(mask, roster)))
            and (erased is None or not obeys(state, (mask(erased),))), "A signed complete witness fails the exact law list")
    return hex(state)


def source_lower_effect(base, births, birth, axes, values, indices):
    """Keep the genuine source write, omit each nominated literal beginning knot separately."""
    require(0 < birth <= len(births), "Source birth lies outside its sealed prefix")
    actual = base + births[:birth]
    result = {}
    with Project(actual) as intact:
        require(all(intact.obtain(axes, w) is None for w in values), "Source word is already possible with the selected write kept")
    for i in indices:
        reduced = base[:i] + base[i + 1:] + births[:birth]
        with Project(reduced) as cut:
            restored = {w: cut.obtain(axes, w) for w in values}
        result[i] = {"lower_law": base[i], "full_source_states": {
            w: literal_state(s, reduced, axes, w, erased=base[i]) if s is not None else None for w, s in restored.items()
        }, "both_restored": all(x is not None for x in restored.values())}
    return result


def compatible_source_words(source, forbidden, measured, target):
    held_values = dict(zip(measured, target, strict=True))
    return [w for w in forbidden if all(held_values[v] == w[i] for i, v in enumerate(source) if v in held_values)]


def raw_cut(source, forbidden, measured, values, removed, roster):
    """Read each signed return, a route through an old forbidden word, and every bypass query."""
    blockers = blocked(source, forbidden)
    details = {}
    with Project(roster) as open_cut, Project(roster, blockers) as restored_only:
        for value in values:
            all_routes = open_cut.obtain(measured, value)
            bypass = restored_only.obtain(measured, value)
            compatible = compatible_source_words(source, forbidden, measured, value)
            paths = {w: open_cut.obtain(measured, value, held(source, w)) for w in compatible}
            paths = {w: literal_state(state, roster, measured, value, erased=removed) for w, state in paths.items() if state is not None}
            if len(compatible) == 1 and len(set(source) - set(measured)) == 1:
                pos, = [i for i, v in enumerate(source) if v not in measured]
                assume = held((source[pos],), compatible[0][pos].translate(FLIP))
                check = open_cut.obtain(measured, value, assume)
                require((check is not None) == (bypass is not None), "Exact old exclusions and opposite retained-source test differ")
            require((all_routes is not None) == (bool(paths) or bypass is not None)
                    and (bypass is None or word(bypass, source) not in forbidden), "The old forbidden words do not exhaust the named route split")
            details[value] = {"possible": all_routes is not None, "any_witness": literal_state(all_routes, roster, measured, value, removed) if all_routes is not None else None,
                              "compatible_old_forbidden_words": compatible, "routes_through_old_forbidden_words": paths,
                              "possible_after_reimposing_only_old_relation": bypass is not None,
                              "allowed_old_word_bypass": literal_state(bypass, roster, measured, value, removed) if bypass is not None else None}
    return {"cut_law": removed, "signed": details, "both_restore": all(r["possible"] for r in details.values()),
            "only_via_old_relation": all(r["possible"] and not r["possible_after_reimposing_only_old_relation"] for r in details.values())}


def same_input_pair(before, after, original_names, axes, lost, sibling):
    """Use disjoint grown values on each side and one common complete original assignment."""
    original = set(original_names)
    first_names = {v for law in before for v in law}
    all_real = {v for law in after for v in law}
    require(original <= first_names and first_names <= all_real and set(axes) <= first_names,
            "A before/after pairing shares nonoriginal values or reads a name before it exists")
    upper = max(all_real) + 1
    right = {v: v if v in original else v + upper for v in all_real}
    formula = clauses(before) + clauses(tuple(tuple(right[v] for v in law) for law in after))
    target = tuple(right[v] for v in axes)
    inputs = held(axes, lost)
    result = {}
    with Glucose4(bootstrap_with=formula) as solver:
        for label, rhs in (("same_complete_original_survives", []), ("same_retained_values_and_opposite_holder", held(target, sibling))):
            if not solver.solve(assumptions=inputs + rhs):
                result[label] = None
                continue
            model = {v - 1 for v in solver.get_model() if v > 0}
            left_bits = sum(1 << v for v in first_names if v in model)
            right_bits = sum(1 << v for v in all_real if right[v] in model)
            require(word(left_bits, original_names) == word(right_bits, original_names)
                    and (not rhs or word(right_bits, axes) == sibling) and obeys(right_bits, tuple(map(mask, after))),
                    "Paired-state certificate changes an original identity or mismatches the retained reading")
            result[label] = {"before": literal_state(left_bits, before, axes, lost), "after": hex(right_bits),
                             "shared_original_hex": hex(left_bits & mask(original_names))}
    return result


def archived_fixture():
    family = "REUSE-LOWER-QUARTET-20261205-001/REUSE-LOWER-QUARTET-20261205-001-E001_next_use"
    seal = "8f568f215f42f27f21cfda89fc700beea1f885d2"
    sha = "69fba7e4be77691ca6d4f00488e20b9ffa95913c887372e6e161f476481305a0"
    selected = read_at(seal, f"artifacts/{family}/result.json", sha)["witness"]
    base = tuple(map(tuple, selected["base"]))
    all_births = tuple(map(tuple, selected["births"]))
    before = base + all_births[:-1]
    old = tuple(selected["old_quartet"])
    recent = tuple(selected["axes"])
    old_missing = selected["old_excluded"]
    new_missing = selected["lost_by_bin"]
    lower_id, source_age = selected["starting_index"], selected["source_birth"]
    assert source_age == len(all_births) - 1
    formation = stages(base + all_births[:source_age - 1], all_births[source_age - 1], old)
    use = stages(before, all_births[-1], recent)
    source_lower = source_lower_effect(base, all_births, source_age, old, old_missing, [lower_id])
    source = raw_cut(old, old_missing, recent, new_missing, all_births[source_age - 1], base + all_births[:source_age - 1] + all_births[source_age:])
    lower = raw_cut(old, old_missing, recent, new_missing, base[lower_id], base[:lower_id] + base[lower_id + 1:] + all_births)
    paired = {w: same_input_pair(before, base + all_births, tuple(range(27)), recent, w,
                                 w[:2] + w[2].translate(FLIP) + w[3:]) for w in new_missing}
    require(formation["newly_lost"] == old_missing and use["newly_lost"] == new_missing
            and source_lower[lower_id]["both_restored"] and source["only_via_old_relation"] and lower["only_via_old_relation"]
            and all(r["same_retained_values_and_opposite_holder"] for r in paired.values()), "The allowed archived positive calibration does not replay")
    near = read_at(seal, f"artifacts/{family}/readings/rank-054.json.gz")
    candidate = near["nearest"]["both_cut_release_with_bypass"]
    law = tuple(near["knot"])
    names = tuple(candidate["axes"])
    lost = [candidate["word"], candidate["complement"]]
    misses = {key: raw_cut(old, old_missing, names, lost, erased, roster + (law,)) for key, (erased, roster) in {
        "omit_source": (all_births[source_age - 1], base + all_births[:source_age - 1]),
        "omit_lower": (base[lower_id], base[:lower_id] + base[lower_id + 1:] + all_births[:-1]),
    }.items()}
    require(all(row["both_restore"] and all(sign["allowed_old_word_bypass"] for sign in row["signed"].values()) for row in misses.values()),
            "The known rank-54 allowed-Q bypass did not survive either independent exact reimposition")
    return {"archive_seal": seal, "source_formation": formation, "source_lower": source_lower, "later_loss": use,
            "only_via_old_Q_on_cut": [source["only_via_old_relation"], lower["only_via_old_relation"]], "two_signed_twin_witnesses": paired,
            "rank54_restores_but_has_bypass": misses}


if __name__ == "__main__":
    import json
    print(json.dumps(archived_fixture(), indent=2))
