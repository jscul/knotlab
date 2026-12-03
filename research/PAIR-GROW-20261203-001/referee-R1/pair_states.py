"""Exact height-two state extensions, with lower third-group words held in bit sets."""
import argparse
import itertools
import json
from pathlib import Path
from time import perf_counter

from collections import Counter


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
ALL = (1 << 512) - 1
# At fixed values of the first two groups a knot can require one third-group bit.
ONES = [sum(1 << w for w in range(512) if w & (1 << i)) for i in range(9)]


def maj(word):
    return int(word.bit_count() >= 2)


def upper_third(w):
    return sum(maj((w >> (3 * j)) & 7) << j for j in range(3))


THIRD = [sum(1 << w for w in range(512) if upper_third(w) == z) for z in range(8)]


def states(knots):
    return [tuple(s) for s in itertools.product(range(2), repeat=9)
            if all(len({s[a], s[b], s[c]}) == 2 for a, b, c in knots)]


def one_pair(knots, j):
    """Return the compatible lower C words for each of the four upper A,B values."""
    result = [0] * 4
    for a, b in itertools.product(range(8), repeat=2):
        permitted = ALL
        for x, y, z in knots:
            assert x // 3 == j and (y - 9) // 3 == j and 18 <= z < 27
            va, vb = (a >> (x % 3)) & 1, (b >> (y % 3)) & 1
            if va == vb:
                permitted &= ONES[z - 18] if va == 0 else (ALL ^ ONES[z - 18])
        result[2 * maj(a) + maj(b)] |= permitted
    return result


def profiles(knots):
    return [one_pair([k for k in knots if k[0] // 3 == j], j) for j in range(3)]


def read(choices, upper):
    jointly_lost = []
    locally_lost = []
    for s in upper:
        c = THIRD[s[6] + 2 * s[7] + 4 * s[8]]
        masks = [c & choices[j][2 * s[j] + s[j + 3]] for j in range(3)]
        if not all(masks):
            locally_lost.append(s)
        if not masks[0] & masks[1] & masks[2]:
            jointly_lost.append(s)
    return jointly_lost, locally_lost


def split_upper_states(upper):
    # When C is constant, constant blocks already realise the state in the enlarged pool.
    # For nonconstant C, equality of upper A_j and B_j forces the two C bits in
    # that crossing pair to be equal. There is at most one such pair. Choose its
    # realisation; setting every other A_i and B_i to their opposite upper
    # constants extends that realisation, regardless of the chosen C contents.
    tally = Counter()
    for s in upper:
        equal_pairs = sum(s[j] == s[j + 3] for j in range(3))
        same_c = len(set(s[6:])) == 1
        assert same_c or equal_pairs <= 1
        tally[(same_c, equal_pairs)] += 1
    return [{"third_group_constant": same_c, "equal_first_two_groups_in_pairs": n, "states": total}
            for (same_c, n), total in sorted(tally.items())]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    begin = perf_counter()
    files = sorted(OUT.glob("h2_*.json"))
    if args.pilot:
        files = [next(OUT.glob("h2_*pair_s_none_R20_12.json"))]
    results = []
    for path in files:
        d = json.loads(path.read_text())
        upper = states(d["layers"]["1"])
        assert len(upper) == 126 and read(profiles([]), upper) == ([], [])
        rows = []
        for r in d["rows"][:1 if args.pilot else None]:
            kinds = [("grown", "knots list"), ("thinned", "thinned list")]
            for kind, field in kinds:
                if field not in r:
                    continue
                kn = list(map(tuple, r[field]))
                choices = profiles(kn)
                jointly, locally = read(choices, upper)
                stored = r[kind]["states of the layer above lost"]
                assert len(jointly) == stored, (path, r["run"], kind, len(jointly), stored)
                rows.append({"run": r["run"], "finished": r["finished"], "list": kind,
                             "states_lost": len(jointly), "lost_by_one_or_more_pairs_alone": len(locally)})
        results.append({"file": path.name, "lists": rows})
    joint_only = sum(v["states_lost"] > v["lost_by_one_or_more_pairs_alone"]
                     for f in results for v in f["lists"])
    out = {"upper_states": 126, "lower_third_group_words": 512, "files": results,
           "lists_with_additional_joint_losses": joint_only, "state_replay_seconds": perf_counter() - begin}
    if args.pilot:
        print(json.dumps(out))
    else:
        out["upper_state_cases"] = split_upper_states(upper)
        (HERE / "pair_states.json").write_text(json.dumps(out, indent=2) + "\n")
        print("Lists with additional joint losses", joint_only)


if __name__ == "__main__":
    main()
