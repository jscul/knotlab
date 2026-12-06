"""Exhaust the registered one-write necessary condition on reached physical uses."""

import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
from hashlib import sha256
from itertools import combinations

from clock391 import path
from chronology370 import names, native_pairs
from origin391 import GROWN, GROUPS, MARK, SLOT, TICKET, git_bytes, origin, read_at, require, save
from read391 import mask_of
from relations370 import FLIP, Project, held
from replay385 import equal
from score385 import born_clock
from source391 import ALIGNED, READINGS, ROUTES, omit


LOCATOR = f"research/{TICKET}/one_birth/options.json"


def forced_words(board, axes, in_word, participants):
    h = axes[SLOT]
    value = in_word[SLOT]
    opposite = value.translate(FLIP)
    # A candidate law can exclude this word only if both of its other
    # present distinctions are always equal to h on this intact word.
    return tuple(v for v in participants if v != h and board.obtain(axes, in_word, held((v,), opposite)) is None)


def measure(case, group, laws, issued):
    count = Counter(dict.fromkeys(("prefixes", "paid_before", "direct_panels", "paid_complete_panels",
                                    "compatible_complementary_pairs", "with_funded_closure", "compatible_panels"), 0))
    sites, unique = [], defaultdict(list)
    births = case["births"] + laws
    born = born_clock(case["base"], births)
    paid_before = True
    for age, (law, row) in enumerate(zip(laws, issued["prefixes"], strict=True), MARK + 1):
        real, cuts = omit(case, births[:age - 1])
        actual = [h for h in law if MARK < born.get(h, 0) < age]
        equal(sorted(actual), row["eligible_holders"], "the exact chronological holder opportunities")
        require(age == row["birth"] and tuple(row["knot"]) == law, "A structural option refers to a different write")
        count.update(prefixes=1, paid_before=paid_before, direct_panels=len(actual))
        if paid_before and actual:
            participants = sorted(names(real))
            registered = native_pairs(real)
            with ExitStack() as stack:
                main = stack.enter_context(Project(real))
                reduced = {k: stack.enter_context(Project(cuts[k][0])) for k in ROUTES}
                for panel in row["panels"]:
                    h = panel["holder"]
                    axes = (GROWN[0], h, *GROWN[1:])
                    require(tuple(panel["axes"]) == axes and panel["slot"] == SLOT, "A prospectively unused slot entered the menu")
                    words = main.table(axes)
                    equal(mask_of(words), panel["before_mask"], "the independent structural pre-use full table")
                    if len(words) != 16:
                        continue
                    count["paid_complete_panels"] += 1
                    take = []
                    for value in "01":
                        lost = "0" + value + "00"
                        values = (lost, lost.translate(FLIP))
                        for sign, w in zip(("0000", "1111"), values, strict=True):
                            checked = {}
                            for key, label in ROUTES.items():
                                source_axis = READINGS[label][0]
                                checked[key] = reduced[key].obtain(axes, w, held(source_axis, ALIGNED[sign][label])) is not None
                            if sign == "0000":
                                available = checked
                            else:
                                equal(checked, available, "both complementary covers of each of the five fixed categories")
                        if not all(available.values()):
                            continue
                        partners = forced_words(main, axes, lost, participants)
                        equal(partners, forced_words(main, axes, values[1], participants),
                              "independent forced partner identities on both signs")
                        supported = []
                        for first, second in combinations(partners, 2):
                            k = tuple(sorted((h, first, second)))
                            require(k not in real, "A claimed possible intact word already violates a written knot")
                            if set(combinations(k, 2)) & registered:
                                supported.append(k)
                                unique[(age, k)].append({"holder": h, "slot": SLOT, "words": values})
                        take.append({"word": lost, "forced_partners": partners, "funded_choices": len(supported)})
                        count.update(compatible_complementary_pairs=1, with_funded_closure=bool(supported))
                    if take:
                        sites.append({"birth": age, "holder": h, "slot": SLOT, "axes": axes, "targets": take})
                        count["compatible_panels"] += 1
        paid_before = row["all_seventeen_paid"]
    return count, sites, [{"stream": group, "birth": age, "knot": knot, "panels": panel} for (age, knot), panel in sorted(unique.items())]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--options-seal", required=True)
    args = cli.parse_args()
    recorded = read_at(args.options_seal, LOCATOR)
    science = recorded["release"]
    case = origin()
    totals, scope, all_options = Counter(), [], []
    for group in GROUPS:
        physical = read_at(science, path(group, "physical"))
        receipts = read_at(science, path(group, "readings"))
        require(physical["terminal_absolute_birth"] == 146 and not physical["decision"],
                "A one-write alternative would read beyond the registered actual stop")
        count, sites, options = measure(case, group, tuple(map(tuple, physical["births"])), receipts)
        totals.update(count)
        scope.append({"stream": group, "sites": sites})
        all_options.extend(options)
    totals["unique_funded_knots"] = len(all_options)
    equal(totals, recorded["counts"], "all finite denominators in the source-supported structural menu")
    equal(scope, recorded["eligible_sites"], "every eligible signed orientation and forced name")
    equal(all_options, recorded["options"], "each payable old-name offer in the finite conditional census")
    result = {"science_seal": science, "options_seal": args.options_seal,
              "issued_sha256": sha256(git_bytes(args.options_seal, LOCATOR)).hexdigest(),
              "counts": totals, "eligible_sites": scope, "options": all_options, "new_random_draws": 0}
    print(save("options_referee.json.gz", result, compressed=True))
    print(dict(totals))


if __name__ == "__main__":
    main()
