"""Exact losses between still intact sixes in a common physical history."""

import argparse
from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
from pathlib import Path
from random import Random


RESEARCH = Path(__file__).resolve().parents[2]
MENU_SOURCE = RESEARCH / "RANDOM-DIFFERENCES-20261212-001" / "draw" / "menus.py"
spec = spec_from_file_location("complete_physical_menus", MENU_SOURCE)
menus = module_from_spec(spec)
spec.loader.exec_module(menus)

WEIGHTINGS = ("uniform_names", "uniform_pairs")


class UntouchedHistory:
    """Only a group's own first use removes it from the intact catalogue."""

    def __init__(self):
        self.tape = menus.PairedHistory()
        self.intact = {}
        self.losses = []
        self.loss_birth_by_group_pair = {}
        self.group_loss_degree = Counter()
        self.disjoint_repeat = None

    def birth(self, pair):
        pair = tuple(sorted(pair))
        old_crosses, old_doubles = self.tape.ids
        active = menus.one_menu(old_crosses, pair)
        double_menu = menus.one_menu(old_doubles, pair)
        for name in pair:
            self.intact.pop(menus.maker(name), None)

        # All other pre-cross menus are untouched factors of the missing set.
        candidates = {birth: group for birth, group in self.intact.items()
                      if menus.one_menu(old_crosses, group) == active}
        fresh = self.tape.birth(pair)
        birth = len(self.tape.pairs)
        new_crosses, new_doubles = self.tape.ids
        self.intact[birth] = fresh

        buckets = defaultdict(lambda: defaultdict(list))
        for group_birth, group in candidates.items():
            assert menus.one_menu(old_doubles, group) == double_menu
            buckets[menus.one_menu(new_doubles, group)][menus.one_menu(new_crosses, group)].append(group_birth)

        affected = []
        for post_cross_parts in buckets.values():
            for left, right in combinations(post_cross_parts.values(), 2):
                affected.extend(tuple(sorted(ids)) for ids in product(left, right))
        if affected:
            self.record_loss(birth, pair, sorted(affected))
        return fresh

    def record_loss(self, birth, pair, affected):
        earlier = self.loss_birth_by_group_pair
        assert len(affected) == len(set(affected))
        assert all(group_pair not in earlier for group_pair in affected)
        if self.disjoint_repeat is None:
            for left, right in affected:
                # No earlier pair contains both, so this is exactly the
                # number of earlier pairs containing neither.
                prior = len(earlier) - self.group_loss_degree[left] - self.group_loss_degree[right]
                if prior:
                    assert prior > 0
                    other = next(group_pair for group_pair in earlier
                                 if left not in group_pair and right not in group_pair)
                    self.disjoint_repeat = [
                        {"birth": earlier[other], "group_pair": other},
                        {"birth": birth, "group_pair": (left, right)},
                    ]
                    break

        for group_pair in affected:
            earlier[group_pair] = birth
            self.group_loss_degree.update(group_pair)
        groups = sorted({group for group_pair in affected for group in group_pair})
        self.losses.append({"birth": birth, "input_pair": pair, "group_pairs": affected,
                            "groups": [{"birth": group, "names": self.intact[group]}
                                       for group in groups]})

    def result(self):
        return {"input_pairs": self.tape.pairs, "losses": self.losses,
                "loss_birth_count": len(self.losses),
                "affected_group_pair_count": len(self.loss_birth_by_group_pair),
                "has_second_loss": len(self.losses) >= 2,
                "disjoint_repeat": self.disjoint_repeat}


def walk(weighting, seed, births):
    history = UntouchedHistory()
    rng = Random(seed)
    denominators = []
    ordered_first_names = []
    for _ in range(births):
        crossed, doubled = history.tape.parts
        pair, eligible, legal = menus.choose(crossed, rng, weighting)
        if weighting == "uniform_names":
            ordered_first_names.append(pair[0])
        menu_id = history.tape.ids[0][pair[0]]
        partners = next(len(group) - 1 for group in crossed if group[0] == menu_id)
        denominators.append((eligible, partners, legal, menus.offer_count(doubled)))
        history.birth(pair)
    return {"weighting": weighting, "seed": seed, "births": births,
            "ordered_first_names": ordered_first_names if weighting == "uniform_names" else None,
            "draw_denominators": denominators, **history.result()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rehearsal", required=True, choices=WEIGHTINGS)
    args = parser.parse_args()
    seed = 4399901 + WEIGHTINGS.index(args.rehearsal)
    case = walk(args.rehearsal, seed, 256)
    assert len(case["input_pairs"]) == len(case["draw_denominators"]) == 256
    print(f"Completed 256 births for timing only ({args.rehearsal}, seed {seed}).")


if __name__ == "__main__":
    main()
