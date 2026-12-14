"""Verify the saved row schemas, prefixes and intact-six inclusions."""

import json
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent


def freeze(value):
    return tuple(map(freeze, value)) if isinstance(value, list) else value


def load(path):
    records = json.loads(path.read_text())
    table = {(n, protection): freeze(rows) for n, protection, rows in records}
    assert len(records) == len(table) and list(table) == sorted(table)
    return table


def validate(table):
    for (n, protection), rows in table.items():
        assert tuple(sorted(set(rows))) == rows
        for row in rows:
            assert tuple(sorted(set(row))) == row
            assert len({key for key, _ in row}) == len(row)
            assert sum(count for _, count in row) == comb(n-6*protection, 2)
            for (loss, old, fresh, other), count in row:
                assert count > 0 and loss in (0, 1)
                assert (old >= 6 if protection else old == 0)
                assert fresh >= 6 or (protection and fresh == 0)
                assert all(part%2 == 0 for part in (old, fresh)+other)
                assert all(part >= 2 for part in other) and tuple(sorted(other)) == other
                assert old+fresh+sum(other) == n+4


def prefix(table, bound):
    return {k: rows for k, rows in table.items() if k[0] <= bound}


def main():
    unrestricted = load(HERE/"through20.json")
    restricted = load(HERE/"intact20.json")
    wanted = {(n, p) for n in range(6,21,2) for p in (0,1) if n > 8*p}
    assert unrestricted.keys() == restricted.keys() == wanted
    for table in (unrestricted, restricted):
        validate(table)
    assert prefix(unrestricted,16) == load(HERE.parent/"checks/small.json")
    assert prefix(unrestricted,18) == load(HERE/"through18.json")
    assert prefix(restricted,18) == load(HERE/"intact18.json")
    assert all(set(restricted[k]) <= set(unrestricted[k]) for k in wanted)
    for n in range(6,21,2):
        old = [len(unrestricted[n,p]) if (n,p) in wanted else None for p in (0,1)]
        intact = [len(restricted[n,p]) if (n,p) in wanted else None for p in (0,1)]
        print(n, old, intact)


if __name__ == "__main__":
    main()
