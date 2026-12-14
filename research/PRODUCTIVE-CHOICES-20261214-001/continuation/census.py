"""Reconstruct whole menus on each named 200-birth time line. No formula for the answers enters the menu."""
import json
import sys
from fractions import Fraction
from pathlib import Path

here = Path(__file__).resolve().parent
replays = here.parent / 'replay'
sys.path[:0] = [str(replays), str(here.parents[1] / 'KEPT-CHANGES-20261214-001/referee-R1')]
from short_tapes import Row, physical_parts
import many

baseline = json.loads((replays / 'many.json').read_text())['cases']['0000']
pairs = list(map(tuple, baseline['final']['named_report_pairs']))


class Menu:
    def __init__(self, rows=()):
        self.rows = list(rows)
        self.lookup()

    def lookup(self):
        self.part = {x: a for a in physical_parts(self.rows) for x in a} if self.rows else dict.fromkeys(range(1, 9), range(1, 9))
        assert len(self.part) == 8+4*len(self.rows)

    def offered(self, pair):
        x, y = pair
        assert x != y
        return self.part[x] is self.part[y]

    def pay(self, x, y, output):
        assert self.offered((x, y))
        row, = Row.read([(x, y, output)])
        self.rows.append(row)
        self.lookup()

    def apply(self, birth):
        self.pay(*birth.pair, birth.output)

    def indices(self, choices):
        return [i for i, pair in enumerate(choices) if self.offered(pair)]


def offers(ops):
    return [row.pair for row in ops]


def combine(menu, plan, outcome, omitted):
    q = 1 + len(plan.named_J)
    a, b = divmod(outcome, q)
    results = []
    for row in plan.branches:
        menu.apply(row)
    for stage, options in enumerate(plan.named_J, 1):
        actual = menu.indices(offers(options))
        assert actual == [outcome]
        results.append(actual)
        if not omitted >> (stage-1) & 1:
            menu.apply(options[outcome])
    for row in plan.decoders:
        menu.apply(row)
    expected = sorted([outcome] + [a*q + s - int(b >= s) for s in range(1, q) if omitted >> (s-1) & 1])
    before = menu.indices(offers(plan.reads))
    assert before == expected
    total = len(menu.part)
    size = len(menu.part[plan.receiver[0]])
    if q == 4:
        assert offers(plan.reads) == pairs and len(menu.rows) == 183-omitted.bit_count()
        # On single omissions verify the two payments together on different receiver names.
        if len(expected) == 2:
            other, = set(before) - {outcome}
            trial = [(pairs[outcome], plan.reads[outcome].output), ((pairs[other][0], plan.receiver[1]), range(1503,1509))]
            for order in (trial, trial[::-1]):
                check = Menu(menu.rows)
                for pair, output in order:
                    check.pay(*pair, output)
    menu.apply(plan.reads[outcome])
    for row in plan.renewed:
        menu.apply(row)
    after = menu.indices([(g[0], plan.receiver[1]) for g in plan.candidates])
    assert after == before
    return dict(omission_mask=omitted, meetings=results, before=before, after=after,
                total=total, acting=size, chance=str(Fraction(2, total*(size-1))))


def history(word):
    writer = many.Writer()
    menu = Menu()
    stocks = [tuple(range(3, 9))]
    triples = []
    first = writer.row('seed', (1, 2))
    menu.apply(first)
    stocks.append(first.output)
    for _ in range(9):
        left, right = stocks[-2:]
        del stocks[-2:]
        for j in range(3):
            row = writer.row('stock', (left[j], right[j]))
            menu.apply(row)
            stocks.append(row.output)
        triples.extend((left[3:], right[3:]))
    choices, adapters, sources = many.inputs(writer, stocks, triples)
    for i, options in enumerate(choices):
        assert menu.indices(offers(options)) == [0, 1]
        value = int(word[i])
        menu.apply(options[value])
        assert not menu.offered(options[1-value].pair)
    for row in adapters:
        menu.apply(row)
    children = []
    for i in (0, 1):
        child = many.assembly(writer, 'child', sources[2*i:2*i+2], stocks[8+i], False)
        combine(menu, child, int(word[2*i:2*i+2],2), 0)
        children.append(child.candidates)
    assert len(menu.rows) == 92
    top = many.assembly(writer, 'parent', children, stocks[10], False)
    actual = None
    results = []
    for bitset in range(8):
        check = Menu(menu.rows)
        results.append(combine(check, top, int(word, 2), bitset))
        if bitset == 0:
            actual = check.rows
            assert len(actual) == 200
            if word == '0000':
                assert list(Row.read([(*r['pair'],r['output']) for r in baseline['all_named_payments']])) == actual
        else:
            drop = {top.named_J[j][int(word, 2)].output for j in range(3) if bitset >> j & 1}
            assert check.rows == [r for r in actual if r.fresh not in drop]
    return results


if __name__ == '__main__':
    print(json.dumps({f'{v:04b}': history(f'{v:04b}') for v in range(1 if '--pilot' in sys.argv else 16)}, indent=1))
