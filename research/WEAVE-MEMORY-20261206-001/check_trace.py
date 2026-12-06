"""Independent certificate of the common obstruction from sixteen physical knots."""
from collections import Counter
from pathlib import Path
import json

FACES = [
    (0, 1, 2), (0, 2, 3), (2, 3, 4), (2, 4, 5), (4, 5, 6),
    (5, 6, 7), (5, 7, 8), (7, 8, 9), (8, 9, 10), (8, 10, 11),
    (10, 11, 12), (11, 12, 13), (11, 13, 14), (13, 14, 15),
    (14, 15, 16), (14, 16, 17),
]


def check_trace():
    prefix = [FACES[0]]
    positions = {0: (0, 0), 1: (1, 0), 2: (0, 1)}
    receipts = []
    for a, b, new_name in FACES[1:]:
        sponsors = [face for face in prefix if a in face and b in face]
        assert len(sponsors) == 1 and new_name not in positions
        opposite, = set(sponsors[0]) - {a, b}
        pos = tuple(left + right - back for left, right, back in
                    zip(positions[a], positions[b], positions[opposite]))
        hits = sorted(name for name, old in positions.items() if old == pos)
        prefix.append((a, b, new_name))
        positions[new_name] = pos
        counts = Counter(name for face in prefix for name in face)
        assert max(counts.values()) <= 4
        receipts.append(dict(knots=len(prefix), payer=[a, b], old_third=opposite,
                             new_name=new_name, position=list(pos), also_here=hits,
                             max_knots_at_one_name=max(counts.values())))
    assert all(not row['also_here'] for row in receipts[:-1])
    assert receipts[-1]['also_here'] == [1]
    return dict(seed=FACES[0], trace=receipts)


if __name__ == "__main__":
    out = Path(__file__).with_name("check_trace.json")
    out.write_text(json.dumps(check_trace(), indent=2) + "\n")
