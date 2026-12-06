"""Direct short truth tables for the limits of the fresh-extension theorem."""

from itertools import combinations, product
import json


def tables(width, roster):
    assignments = [values for values in product("01", repeat=width)
                   if all(len({values[v] for v in law}) == 2 for law in roster)]
    return ({
        names: sorted({"".join(row[i] for i in names) for row in assignments})
        for names in combinations(range(width), 3)
    }, len(assignments))


def missing_words(width, roster):
    table, models = tables(width, roster)
    gaps = []
    for names, words in table.items():
        required = {"".join(w) for w in product("01", repeat=3)}
        if names in roster:
            required -= {"000", "111"}
        assert set(words) <= required
        if missing := sorted(required - set(words)):
            gaps.append({"triple": names, "missing_required_words": missing})
    return gaps, models


def row(width, old, payer, holder):
    x, z = payer
    appending = tuple(sorted((*payer, holder)))
    assert appending not in old
    held = any(set(payer) < set(knot) for knot in old)
    common_pairs = [pair for pair in combinations(sorted(set(range(width)) - set(payer)), 2)
                    if all(tuple(sorted((*pair, w))) in old for w in (x, z))]
    old_gaps, old_models = missing_words(width, old)
    new_width = width + (holder == width)
    after_gaps, after_models = missing_words(new_width, (*old, appending))
    return {"old_width": width, "roster": old, "payer": payer, "payer_held": held, "holder": holder,
            "common_pairs": common_pairs, "appending": appending, "old_gaps": old_gaps,
            "new_gaps": after_gaps, "old_complete_assignments": old_models, "new_complete_assignments": after_models}


def main():
    reuse = row(5, ((0, 1, 2), (0, 3, 4)), (1, 2), 3)
    assert reuse["payer_held"] and not reuse["common_pairs"] and not reuse["old_gaps"]
    assert {"triple": (1, 2, 4), "missing_required_words": ["001", "110"]} in reuse["new_gaps"]
    overlap = row(4, ((0, 1, 2), (0, 1, 3), (1, 2, 3)), (2, 3), 0)
    assert overlap["payer_held"] and overlap["common_pairs"] == [(0, 1)]
    assert not overlap["old_gaps"] and not overlap["new_gaps"] and overlap["new_complete_assignments"] == 6
    unfaithful = row(5, ((0, 1, 2), (0, 1, 3), (2, 3, 4)), (0, 1), 5)
    gap = {"triple": (0, 1, 4), "missing_required_words": ["001", "110"]}
    assert unfaithful["payer_held"] and not unfaithful["common_pairs"]
    assert gap in unfaithful["old_gaps"] and gap in unfaithful["new_gaps"]
    unheld = row(5, ((0, 1, 2), (0, 3, 4)), (1, 3), 5)
    assert not (unheld["payer_held"] or unheld["common_pairs"] or unheld["old_gaps"] or unheld["new_gaps"])
    print(json.dumps({"reuse_fails_without_common_pair": reuse, "reuse_passes_when_common_pair_contains_holder": overlap,
                      "unfaithful_parent_remains_unfaithful": unfaithful, "unheld_but_logically_faithful": unheld},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
