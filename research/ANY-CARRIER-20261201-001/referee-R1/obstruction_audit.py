"""A four-law cover needs two blocks whose first and second holders it supplies.

The four laws of either parity on two members per block meet pairwise. Each of
the six pairs of laws shares a different member. Disjoint pairs of laws use
the two members of the same block. A member is called internal here when its
first and second holders in the entire history are its two cover laws.

For two cover laws holding one member, if neither takes it, those two laws
are its first and second holders. Both start or their rounds differ by one.
If just one takes it, its round is strictly later. In particular, two laws
sharing a member in a common positive round must both take it. These facts
hold for a selection of laws inside an arbitrarily larger history. Starts
hold each distinction at most twice and do not take. Each birth takes at most
once, and each loose distinction goes to exactly one birth in the next round.

Choose the latest cover round r. If all four laws start, every member is
internal. If r = 1 with one latest law, the only possible take is that law's
single take. In the remaining cases r is positive. At most two of the laws
can be born in any one positive round, since a third would force two different
takes on each. If two are latest, they both take their common member. Each
receives its other two members from the other two laws, which are in round
r - 1. All four members thereby received are internal. If the latest law is
alone and r >= 2, it receives at least two members from laws of round r - 1.
Exactly two laws are in that positive round and they both take their common
member. Each receives its member shared with the fourth law from that law,
in round r - 2. Again four members are internal. In both cases they are the
four meetings between two disjoint pairs of laws. The other two meetings use
one block, so both used members in each of two whole blocks are internal.

Two covers on different block triples have disjoint laws. Both cannot supply
the first and second holders of two members in the same three-member block,
since two such pairs intersect. Thus m four-law covers require at least 2m
used blocks. The four-triple minimal middle binding uses six. Five or more
triples have at most nine. This excludes all the recorded four-law carriers.

For arbitrary covers write n for their total law count and D for their used
members. The take count gives 3n - 2D <= sum_x (h(x)-2)_+ <= n - 2,
so n <= D - 1, even with single holders. On the four-triple binding D <= 18
and n <= 17. At least three covers have four laws. Those three consume all
six blocks. A different direct cover cannot use two blocks in each of which
another cover supplies the first and second holders of two members. Give the lone
member outside the supplied pair in each of those two blocks value 1, and set
all other members to 0. The third block is all zero. A law using neither 1
would need two takes. Every permitted law thus sees both values, while all
three block majorities are zero. On six middle triples n <= 26 implies at
least four four-law covers. These consume eight of nine blocks. Each remaining
triple has at least two such blocks and is excluded by the same assignment.
Seven or more triples already need at least 28 laws. The case of five middle
triples with larger direct covers is outside this check.

The finite recount below uses only the pair facts in the second paragraph.
It also reads archived settings that changed dealing or the number of takes.
It imports no study code and performs no engine replay.
"""

import argparse
import itertools
import json
from collections import Counter
from pathlib import Path


DIRECTORY = Path(__file__).resolve().parent
STUDY = DIRECTORY.parent
PREDECESSOR = STUDY.parent / "LAY-TWO-20261201-001"
LAWS = tuple(range(4))
MEMBERS = tuple(itertools.combinations(LAWS, 2))
BLOCKS = (
    ((0, 1), (2, 3)),
    ((0, 2), (1, 3)),
    ((0, 3), (1, 2)),
)


def normalized_rounds():
    """Only start, equality, adjacency and strict order occur in the pair facts."""
    for times in itertools.product(range(1, 5), repeat=4):
        layers = sorted(set(times))
        if layers != list(range(1, len(layers) + 1)):
            continue
        for first in (0, 1):
            for differences in itertools.product((1, 2), repeat=len(layers) - 1):
                values = [first]
                for difference in differences:
                    values.append(values[-1] + difference)
                yield tuple(values[layer - 1] for layer in times)


def options(rounds):
    for knot in LAWS:
        if rounds[knot] == 0:
            yield (None,)
        else:
            yield (None, *(other for other in LAWS if other != knot))


def pair_facts(rounds, takes):
    for left, right in MEMBERS:
        left_takes = takes[left] == right
        right_takes = takes[right] == left
        if left_takes and not right_takes and rounds[left] <= rounds[right]:
            return False
        if right_takes and not left_takes and rounds[right] <= rounds[left]:
            return False
        if not left_takes and not right_takes:
            if rounds[left] == rounds[right] == 0:
                continue
            if abs(rounds[left] - rounds[right]) != 1:
                return False
    return True


def local_recount(pilot):
    schedules = normalized_rounds()
    if pilot:
        schedules = itertools.islice(schedules, 40)
    accepted_by_blocks = Counter()
    accepted_by_rounds = Counter()
    examples = {}
    visited = profiles = allowed = 0
    for rounds in schedules:
        profiles += 1
        for takes in itertools.product(*options(rounds)):
            visited += 1
            if not pair_facts(rounds, takes):
                continue
            allowed += 1
            full_blocks = [
                i for i, pairs in enumerate(BLOCKS)
                if all(takes[a] != b and takes[b] != a for a, b in pairs)
            ]
            count = len(full_blocks)
            accepted_by_blocks[count] += 1
            accepted_by_rounds[str(tuple(sorted(rounds)))] += 1
            if count not in examples:
                examples[count] = {
                    "rounds": rounds, "partner_on_taken_member_or_null": takes,
                    "blocks_with_both_members_internal": full_blocks,
                }
    assert accepted_by_blocks and min(accepted_by_blocks) >= 2
    return {
        "normalized_round_tuples": profiles,
        "round_and_take_assignments_tested": visited,
        "assignments_satisfying_necessary_pair_facts": allowed,
        "by_number_of_blocks_with_both_members_internal": accepted_by_blocks,
        "by_sorted_normalized_rounds": accepted_by_rounds, "examples": examples,
    }


def bound_table():
    data = json.loads((STUDY / "out/minimal.json").read_text())
    rows = json.loads((STUDY / "out/bindcheck.json").read_text())
    combined = {}
    for index, middle in enumerate(data["classes"]):
        triples = middle["representative"]
        key = (len(triples), len({(g, b) for t in triples for g, b in enumerate(t)}))
        m, used_blocks = key
        assert 2 * m > used_blocks
        item = combined.setdefault(key, {
            "middle_triples": m, "used_blocks": used_blocks, "blocks_needed": 2 * m,
            "deposited_middle_classes": 0, "deposited_growth_rows": 0,
        })
        item["deposited_middle_classes"] += 1
        item["deposited_growth_rows"] += rows.get(str(index), {}).get("carriers", 0)
    return [v for _, v in sorted(combined.items())]


def two_block_assignments():
    """Test all choices of two supplied pairs and all crossing laws still possible."""
    tested = laws = constant = 0
    for left, right in itertools.combinations(range(3), 2):
        for left_one, right_one in itertools.product(range(3), repeat=2):
            ones = {(left, left_one), (right, right_one)}
            tested += 1
            for law in itertools.product(range(3), repeat=3):
                if (left, law[left]) not in ones and (right, law[right]) not in ones:
                    continue
                values = {(position, member) in ones for position, member in enumerate(law)}
                laws += 1
                constant += len(values) == 1
    assert tested == 27 and laws == 405 and constant == 0
    return {"pairs_of_blocks_and_unclaimed_members": tested, "law_tests": laws,
            "constant_law_tests_under_the_equal_majorities_witness": constant}


def archived_alternatives():
    """Read a representative from each admitted change of the local timing rules."""
    data = json.loads((PREDECESSOR / "out/probes.json").read_text())
    out = []
    for row in data:
        if (row["stage"] != "L16-0000" or row["floor"] != "FLOOR0"
                or row["result"] != "sat"):
            continue
        roles = {tuple(map(int, key.split(":"))): value for key, value in row["roles"].items()}
        r = row["rounds_of"]
        groups = {}
        for law in range(16):
            members = [x for i, x in roles if i == law]
            groups.setdefault(tuple(sorted(x // 3 for x in members)), []).append(law)
        assert len(groups) == 4
        counts = []
        for group, group_laws in sorted(groups.items()):
            internal = {
                d for i, d in roles if i in group_laws
                and {roles.get((j, d)) for j in group_laws} >= {1, 2}
            }
            counts.append(sum(sum(x // 3 == block for x in internal) == 2 for block in group))
        assert min(counts) < 2
        out.append({
            "dealing": row["dealing"], "take_limit": row["takes per birth"],
            "blocks_with_both_members_internal_by_cover": counts,
            "rounds": r,
        })
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    result = {"pilot": args.pilot, "local_cover": local_recount(args.pilot),
              "middle_classes": bound_table(), "outside_cover_witness": two_block_assignments(),
              "archived_relaxed_role_assignments_on_the_four_cover_layout": archived_alternatives()}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
