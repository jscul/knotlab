"""Use only named full-state tables to recover offers, then compare to direct reading."""
import json
from states.check import Table, BINARY
from finite.reader import read_knots
from sys import argv


def recover(table):
    result = set()
    while len(table.names) > 2:
        leaves = table.single_use()
        if not leaves:
            raise ValueError("no single-use distinction")
        x = min(leaves)
        pair, = leaves[x]
        result.add(frozenset((x,*pair)))
        table = table.forget(x)
    if len(table.names)!=2 or table.allowed!=15:
        raise ValueError("expected a free final pair")
    return result


def permitted(table):
    """For the promised class only. A possible input is an arbitrary named relation."""
    triples = recover(table)
    reading = read_knots(triples)
    if reading.error:
        raise ValueError(reading.error)
    return triples, reading


def run(width):
    # The next claim from B and P is one physical knot past the two completed meetings.
    source = (*BINARY, (21,22,23))
    expected_all = source[:width-2]
    columns = tuple(range(width,0,-1))
    states = Table.from_written(columns,expected_all)
    triples,reading = permitted(states)
    assert triples == {frozenset(t) for t in expected_all}
    expected = read_knots(expected_all)
    assert reading.pairs == expected.pairs
    assert {r.assignment for r in reading.assignments} == {r.assignment for r in expected.assignments}
    return dict(names=width,allowed=states.allowed.bit_count(),recovered=len(triples),
                assignments=len(reading.assignments),pairs=sorted(sorted(p) for p in reading.pairs))


if __name__ == '__main__':
    print(json.dumps([run(n) for n in ([12] if '--small' in argv else [6,8,10,12,22,23])],indent=2))
