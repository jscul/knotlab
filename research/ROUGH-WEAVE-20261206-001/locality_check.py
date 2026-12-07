"""Test the indexed birth menu on the same neighbourhood in two different wholes."""
from itertools import permutations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / (HERE.name + "A")))
from accretion import Growth


def decoded_menu(state):
    return ({tuple(sorted(p)) for p in state.fresh.cards}, set(state.close.cards))


def main():
    # The independent ABC, ABD, ACE patch admits ADE as its first old write at A.
    rows = [(0, 1, 2), (0, 1, 3), (0, 2, 4)]
    separate = (5, 6, 7)
    primary = Growth.replay(rows)
    pairs, old = decoded_menu(primary)
    assert (0, 3, 4) in old
    mapped_cases = 0
    for starts in permutations(range(3)):
        for tails in ((3, 4), (4, 3)):
            renaming = starts + tails
            encoded = [tuple(sorted(renaming[v] for v in row)) for row in rows]
            # Build the roster directly so the test does not require names to be born in numeric order.
            relabelled = Growth()
            for row in encoded[1:]:
                relabelled.write(row)
            assert decoded_menu(relabelled) == (
                {tuple(sorted(renaming[v] for v in p)) for p in pairs},
                {tuple(sorted(renaming[v] for v in t)) for t in old},
            )
            # This disconnected control is deliberately supplied, never enrolled as a grown history.
            relabelled.write(separate)
            p_after, t_after = decoded_menu(relabelled)
            assert t_after == {tuple(sorted(renaming[v] for v in t)) for t in old}
            assert p_after == {tuple(sorted(renaming[v] for v in p)) for p in pairs} | {(5, 6), (5, 7), (6, 7)}
            mapped_cases += 1
    return dict(seed_patch=rows, disconnected_control=separate, relabellings=mapped_cases,
                initial_fresh_pairs=sorted(pairs), initial_old_knots=sorted(old),
                conclusion="Distant knots add their own three fresh possibilities. Every existing local offer survives.")

if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
