"""Enumerate the public syntax of offers on the sealed birth-71 roster."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
SEAL = "1bf063ebf602413cba3251bb4f72175bc6d577b6"
FAMILY = "REQUEST-AND-FURTHER-USE-20261205-001"
PHYSICAL = f"artifacts/{FAMILY}/{FAMILY}-E001_two_tests/physical/group-2.json"
AGE, HOLDER = 71, 46
HOLDER_BIRTH = (12, 15, 46)
STAGE_SHA = "5d9923804a8bb14b7fd48407590ec64f957d7a864755598674a5bf11f0e26e23"


def require(condition, note):
    if not condition:
        raise ValueError(note)


def git_bytes(seal, path):
    return subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)


def stamp(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def sealed_prefix():
    raw = git_bytes(SEAL, PHYSICAL)
    physical = json.loads(raw)
    origin = physical["origin"]
    parents = {}
    for name in ("donor", "history"):
        ref = origin[name]
        data = git_bytes(ref["revision"], ref["path"])
        require(sha256(data).hexdigest() == ref["sha256"], "A sealed parent file changed")
        parents[name] = json.loads(data)
    anchor = origin["birth"]
    prior = parents["donor"]["base"] + parents["history"]["births"][:anchor]
    require(anchor == physical["birth_offset"] == 51 and stamp(prior) == origin["stage_sha256"] == physical["whole_source_stage"],
            "The continuation does not begin at the sealed birth-51 roster")
    stop = AGE - anchor
    stage = tuple(map(tuple, prior + physical["births"][:stop]))
    event = physical["accepted_events"][stop - 1]
    require(event["absolute_birth"] == AGE and tuple(event["knot"]) == stage[-1] == HOLDER_BIRTH
            and event["third"] == HOLDER and event["held_pair"] == [12, 15]
            and stamp(stage) == event["stage_sha256"] == STAGE_SHA
            and HOLDER not in {v for knot in stage[:-1] for v in knot}, "The holder was not newly introduced at 71")
    relevant = [r for r in physical["growth_sources"] if Path(r["file"]).name in ("free_stream.py", "growth.py")]
    require(len(relevant) == 2 and all(sha256(git_bytes(SEAL, r["file"])).hexdigest() == r["sha256"] for r in relevant),
            "The stored draw implementations differ from their sealed identities")
    return stage, {"physical": {"revision": SEAL, "path": PHYSICAL, "sha256": sha256(raw).hexdigest()},
                   "parent": origin, "proposer": relevant, "ordered_stage_sha256": STAGE_SHA}


def held_pairs(roster):
    return {pair for knot in roster for pair in combinations(knot, 2)}


def catalogue(stage, holder):
    """Return old and fresh syntactic offers, grouped by the triple they would write."""
    written = set(stage)
    names = {v for knot in stage for v in knot}
    width = len(names)
    require(len(stage) == len(written) and names == set(range(width)) and holder in names, "Unexpected declared names or repeated law")
    old, fresh = defaultdict(list), defaultdict(list)
    for pair in sorted(held_pairs(stage)):
        for third in range(width + 1):
            if third in pair:
                continue
            knot = tuple(sorted((*pair, third)))
            if holder in knot and knot not in written:
                (fresh if third == width else old)[knot].append((pair, third))
    # Also enumerate from physical old knots, without iterating through proposed payer labels.
    back = {}
    available = held_pairs(stage)
    for a, b in combinations(sorted(names - {holder}), 2):
        knot = tuple(sorted((a, b, holder)))
        aliases = [(pair, next(iter(set(knot) - set(pair)))) for pair in combinations(knot, 2) if pair in available]
        if aliases and knot not in written:
            back[knot] = aliases
    require(dict(old) == back, "The physical and payer-label enumerations differ")
    return dict(sorted(old.items())), dict(sorted(fresh.items()))


def counts(grouped, holder):
    labels = Counter()
    by_role = Counter()
    for aliases in grouped.values():
        roles = ["holder_as_payer" if holder in pair else "holder_as_third" for pair, _ in aliases]
        labels.update(roles)
        by_role[roles[0] if len(set(roles)) == 1 else "both_roles"] += 1
    return {"labels": sum(labels.values()), "distinct_physical_knots": len(grouped),
            "label_roles": dict(labels), "knot_roles": dict(by_role),
            "alias_multiplicities": dict(sorted(Counter(map(len, grouped.values())).items())),
            "catalogue_sha256": stamp(list(grouped.items()))}


def probability_bias(old_bias, width, held, old_labels, fresh_labels, old_pays, all_old_labels):
    old_label = old_bias / (width * held)
    fresh_label = (1 - old_bias) / held
    focus = old_labels * old_label + fresh_labels * fresh_label
    syntax = all_old_labels * old_label + held * fresh_label
    return {"old_bias": old_bias, "raw_focus_mass": focus, "raw_any_novel_valid_mass": syntax,
            "focus_given_novel_valid": focus / syntax,
            "given_focus": {"old": old_labels * old_label / focus, "fresh": fresh_labels * fresh_label / focus,
                            "holder_as_payer": (old_pays * old_label + fresh_labels * fresh_label) / focus,
                            "holder_as_third": (old_labels - old_pays) * old_label / focus,
                            "one_alias_old_knot": old_label / focus, "two_alias_old_knot": 2 * old_label / focus,
                            "one_alias_fresh_knot": fresh_label / focus}}


def common_pair_fixture():
    target = (0, 1, 2)
    real = ((0, 1, 3), (0, 2, 4), (1, 5, 6), (3, 5, 6))
    aliases = [pair for pair in combinations(target, 2) if pair in held_pairs(real)]
    require(aliases == [(0, 1), (0, 2)], "Wrong toy alias set")
    examples = {}
    for name, comparison in (("one_common_pair", real[1:]), ("two_common_pairs", real)):
        common = [pair for pair in aliases if pair in held_pairs(comparison)]
        examples[name] = {"comparison": comparison, "common_pairs": common,
                          "per_draw": [{"drawn_pair": pair, "both_hold_drawn": pair in common,
                                        "drawn_preferred_common_choice": pair if pair in common else common[0]}
                                       for pair in aliases]}
    require([r["both_hold_drawn"] for r in examples["one_common_pair"]["per_draw"]] == [False, True]
            and [r["drawn_preferred_common_choice"] for r in examples["two_common_pairs"]["per_draw"]] == aliases,
            "The toy fails to distinguish common availability from the drawn payer")
    return {"knot": target, "physical_prior": real, "funding_only": examples}


def run():
    stage, refs = sealed_prefix()
    old, fresh = catalogue(stage, HOLDER)
    old_counts, fresh_counts = counts(old, HOLDER), counts(fresh, HOLDER)
    width, held = 1 + max(map(max, stage)), len(held_pairs(stage))
    all_old_labels = held * (width - 2) - 3 * len(stage)
    require(len(stage) == 103 and width == 47 and held == 195 and old_counts["alias_multiplicities"] == {1: 242, 2: 19}
            and old_counts["label_roles"] == {"holder_as_payer": 88, "holder_as_third": 192}
            and old_counts["knot_roles"] == {"holder_as_payer": 69, "holder_as_third": 173, "both_roles": 19}
            and tuple(fresh) == ((12, 46, 47), (15, 46, 47)) and fresh_counts["labels"] == 2, "The sealed count differs")
    n_old, n_fresh = old_counts["labels"], fresh_counts["labels"]
    p_args = (width, held, n_old, n_fresh, old_counts["label_roles"]["holder_as_payer"], all_old_labels)
    total = len(old) + len(fresh)
    return {"archive": refs, "age": AGE, "holder": HOLDER, "holder_birth": HOLDER_BIRTH, "laws": len(stage),
            "names": width, "held_pairs": held, "pairs_holding_holder": sorted(p for p in held_pairs(stage) if HOLDER in p),
            "focus": "Distinct third name, knot unwritten, and holder 46 in the knot, before any gate",
            "old": old_counts, "fresh": {**fresh_counts, "catalogue": list(fresh.items())},
            "double_alias_old_knots": [knot for knot, aliases in old.items() if len(aliases) == 2],
            "old_raw_labels": held * width, "old_collisions": 2 * held, "old_written_repeats": 3 * len(stage),
            "all_novel_valid_old_labels": all_old_labels, "all_novel_valid_fresh_labels": held,
            "uniform_distinct_knots_in_focus": {"knot": Fraction(1, total), "fresh": Fraction(len(fresh), total)},
            "uniform_labels_in_focus": {"label": Fraction(1, n_old + n_fresh), "fresh": Fraction(n_fresh, n_old + n_fresh)},
            "weighted_given_old_focus": {"holder_as_payer": Fraction(88, n_old), "holder_as_third": Fraction(192, n_old),
                                         "one_alias_knot": Fraction(1, n_old), "two_alias_knot": Fraction(2, n_old)},
            "W_pair_ideal": probability_bias(Fraction(9, 10), *p_args),
            "W_pair_binary64_threshold": probability_bias(Fraction.from_float(0.9), *p_args),
            "toy_funding": common_pair_fixture()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    opts = parser.parse_args()
    result = run()
    encoded = (json.dumps(result, indent=2, sort_keys=True, default=str) + "\n").encode("ascii")
    if opts.write:
        path = Path(__file__).with_suffix(".json")
        if path.exists():
            require(path.read_bytes() == encoded, "The saved syntax receipt differs")
        else:
            with path.open("xb") as out:
                out.write(encoded)
    print(f"Birth-71 alias receipt SHA-256 {sha256(encoded).hexdigest()}")
