"""Check the two separate strong, named links after forming the bank of fours."""
from pathlib import Path
from sys import argv, path

research = Path(__file__).resolve().parents[2]
path.insert(0, str(research / "FIRST-USE-20261215-001/replay"))
from first import Diagram, Replay, Row, SEED, checked, meeting, row
from past import rows_for


def tape(repeats):
    rows = list(rows_for(((1, 2), (3, 4), (7, 13))))
    index_j = len(rows) - 1
    a, b, q = (p.fresh for p in rows[-3:])

    def service(x, y):
        payment = row(len(rows) + 1, (x, y))
        rows.append(payment)
        return payment.fresh

    left = service(q[0], b[2])
    right = service(q[1], b[3])
    spare_f = service(a[1], q[2])
    spare_z = service(a[2], q[3])
    for _ in range(repeats):
        shortened = left
        left, right = service(left[0], right[0]), service(left[1], right[1])
    index_double = len(rows)
    u = service(shortened[2], shortened[3])
    index_f = len(rows)
    y = service(a[3], spare_f[0])
    service(u[0], y[0])
    return (
        rows, index_j, index_double, index_f, (b[0], b[1]), (u[1], u[2]),
        ((43, a[4]), (a[4], spare_z[0]), (shortened[4], spare_z[0])),
    )


def check(repeats):
    rows, index_j, index_double, index_f, rival_j, rival_f, watches = tape(repeats)
    diagram = Diagram()
    initial = ((diagram.primitive(SEED), frozenset(SEED)), Replay.start())

    def play():
        states = [initial]
        for payment in rows:
            states.append(checked(diagram, states[-1], payment, reverse=True))
        return states

    actual = play()
    for index, watch in zip((index_j, index_f, index_f + 1), watches):
        assert meeting(diagram, actual[index], watch)
        assert not meeting(diagram, actual[index + 1], watch)
    state = actual[index_double][1].state
    assert len(state.part_of(rows[index_double].x)) == 30 + 8 * repeats
    for index, target, rival, before_watch, target_watch in (
        (index_j, index_f, rival_j, watches[0], watches[1]),
        (index_f, index_f + 1, rival_f, watches[1], watches[2]),
    ):
        old = rows[index]
        altered = Row(*rival, old.fresh, old.fresh_mask)
        current = checked(diagram, actual[index], altered, reverse=True)
        assert meeting(diagram, current, before_watch)
        for payment in rows[index + 1 : target]:
            current = checked(diagram, current, payment, reverse=True)
        assert meeting(diagram, current, target_watch)
        current = checked(diagram, current, rows[target], reverse=True)
        assert meeting(diagram, current, target_watch)
    print(f"{repeats} rounds, ranks {index_j + 1}, {index_f + 1}, {index_f + 2}, "
          f"watches {watches}, both legal single replacements restore both watches.")


if __name__ == "__main__":
    number = int(argv[1]) if len(argv) > 1 else 1
    assert number >= 1
    check(number)
