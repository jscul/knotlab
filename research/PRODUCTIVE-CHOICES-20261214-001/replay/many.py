"""Exact physical replay of the 200-birth four-input, sixteen-answer construction."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import count, groupby, product
import json
import sys

from pysat.card import CardEnc
from pysat.solvers import Solver

import check

sys.setrecursionlimit(4000)


class Tape:
    def __init__(self, diagram=None, missing=None, live=range(1, 9), rows=()):
        self.diagram = diagram or check.R.FIRST.DIAGRAM()
        self.live = frozenset(live)
        self.missing = self.diagram.weight(self.live, (2, 4, 6)) if missing is None else missing
        self.rows = list(rows)

    def copy(self):
        return Tape(self.diagram, self.missing, self.live, self.rows)

    def status(self, pair):
        if not set(pair) <= self.live:
            return "absent"
        d, h = self.diagram, self.missing
        last = max(pair)

        @cache
        def compatible(a, b):
            if a == 0 or b == 0:
                return False
            if a == 1 or b == 1:
                return True
            u, a0, a1 = d.nodes[a]
            v, b0, b1 = d.nodes[b]
            name = min(u, v)
            if name > last and (a == b or d.complements.get(a) == b):
                return a == b
            if u > v:
                a0 = a1 = a
            if v > u:
                b0 = b1 = b
            if name in pair:
                b0, b1 = b1, b0
            return compatible(a0, b0) or compatible(a1, b1)

        yes = compatible(h, h)
        compatible.cache_clear()
        return "legal" if yes else "refused"

    def pay(self, row):
        assert set(row.pair) <= self.live and set(row.output).isdisjoint(self.live)
        scratch = check.R.FIRST.DIAGRAM()
        old = self.diagram.copy_to(self.missing, scratch)
        replacement = check.R.reverse_write(scratch, old, row.pair, row.output)
        assert replacement, (len(self.rows), row)
        self.diagram = check.R.FIRST.DIAGRAM()
        self.missing = scratch.copy_to(replacement, self.diagram)
        self.live = (self.live - set(row.pair)) | set(row.output)
        self.rows.append(row)


def name_mask(names):
    return sum(1 << n for n in names)


class RawMenu:
    """Reuse the constant-exception formula across all trials at one cut."""

    def __init__(self, rows):
        raw = check.RAW.MissingQuery(rows)
        self.live = raw.live
        self.cached = {}
        self.base = []
        clauses = self.base
        next_var = max(raw.live)

        @cache
        def parity(mask):
            nonlocal next_var
            b = mask.bit_length() - 1
            others = mask ^ (1 << b)
            if not others:
                return b
            a = parity(others)
            next_var += 1
            z = next_var
            clauses.extend(([a, b, -z], [-a, -b, -z], [-a, b, z], [a, -b, z]))
            return z

        total = parity(name_mask(raw.live))
        self.base.append([total if raw.total else -total])
        self.patterns = []
        for v, exterior in enumerate(raw.holders):
            components = []
            for vertices in raw.rest(v):
                names = set().union(*(raw.holders[w] for w in vertices))
                offset = len(vertices) % 2
                if 2 * len(names) > len(raw.live):
                    names = raw.live - names
                    offset ^= raw.total
                join_parity = sum(raw.adjacent[v][w] for w in vertices) % 2
                components.append((name_mask(names), offset, join_parity))
            for bit in (0, 1):
                tests = [(1 << n, bit) for n in exterior]
                tests.extend((mask, off ^ (bit * join)) for mask, off, join in components)
                if any(required for mask, required in tests if not mask):
                    continue
                terms = tuple(((-1 if required else 1) * parity(mask), mask)
                              for mask, required in tests if mask)
                self.patterns.append(terms)
                self.base.append([lit for lit, _ in terms])
        parity.cache_clear()
        self.last_variable = next_var

    def shifted(self, pair):
        flips = name_mask(pair)
        return [[-lit if (mask & flips).bit_count() % 2 else lit for lit, mask in clause]
                for clause in self.patterns]

    def status(self, pair):
        if not set(pair) <= self.live:
            return "absent"
        pair = tuple(sorted(pair))
        if pair not in self.cached:
            with Solver(name="cadical195", bootstrap_with=self.base + self.shifted(pair)) as solver:
                self.cached[pair] = "legal" if solver.solve() else "refused"
        return self.cached[pair]

    def partners(self, payer, candidates):
        """Read all possible choices of a common second payer in one raw formula."""
        candidates = tuple(n for n in candidates if n in self.live)
        if payer not in self.live or not candidates:
            return set()
        select = dict(zip(candidates, count(self.last_variable+1)))
        names = tuple(select)
        mask_candidates = name_mask(names)
        card = CardEnc.equals(list(select.values()), 1, top_id=max(select.values()))
        clauses = self.base + card.clauses
        next_var = card.nv

        @cache
        def toggled(old, scope):
            nonlocal next_var
            in_scope = scope & mask_candidates
            flip_payer = bool(scope & (1 << payer))
            if not in_scope or in_scope == mask_candidates:
                return -old if flip_payer ^ bool(in_scope) else old
            next_var += 1
            second = next_var
            choices = [select[n] for n in names if in_scope & (1 << n)]
            clauses.append([-second, *choices])
            clauses.extend([-item, second] for item in choices)
            next_var += 1
            new = next_var
            clauses.extend(([old, second, -new], [-old, -second, -new],
                            [-old, second, new], [old, -second, new]))
            return -new if flip_payer else new

        clauses.extend([toggled(abs(lit), scope) * (-1 if lit < 0 else 1) for lit, scope in row]
                       for row in self.patterns)
        toggled.cache_clear()
        reverse = {value: name for name, value in select.items()}
        accepted = set()
        with Solver(name="cadical195", bootstrap_with=clauses) as solver:
            while solver.solve():
                sel, = [v for v in solver.get_model() if v in reverse]
                accepted.add(reverse[sel])
                solver.add_clause([-sel])
        return accepted


class LiteralTape:
    def __init__(self, rows, live, strict=False):
        self.rows = list(rows)
        self.live = frozenset(live)
        self.strict = strict

    def copy(self):
        return LiteralTape(self.rows, self.live, self.strict)

    def status(self, pair):
        if not set(pair) <= self.live:
            return "absent"
        return RawMenu(self.rows).status(pair)

    def offers(self, pairs):
        menu = RawMenu(self.rows)
        result = {}
        for payer, grouped in groupby(sorted(pairs, key=lambda p: p[1]), key=lambda p: p[1]):
            recipients = [p[0] for p in grouped]
            names = menu.partners(payer, recipients)
            for other in recipients:
                if payer not in self.live or other not in self.live:
                    result[other, payer] = "absent"
                else:
                    result[other, payer] = "legal" if other in names else "refused"
        return [result[pair] for pair in pairs]

    def pay(self, row):
        assert set(row.pair) <= self.live
        if self.strict:
            assert self.status(row.pair) == "legal", (len(self.rows), row)
        assert set(row.output).isdisjoint(self.live)
        self.live = (self.live - set(row.pair)) | set(row.output)
        self.rows.append(row)


def draw_price(tape, pair):
    pools = check.RAW.MissingQuery(tape.rows).holders
    payer = pair[0]
    represented = [sorted(pool - {payer}) for pool in pools if pool - {payer}]
    menu = RawMenu(tape.rows)
    degree = sum(len(group) for group in represented if menu.status((payer, group[0])) == "legal")
    assert degree
    return degree + 1, Fraction(2, len(tape.live) * degree)


class Writer:
    def __init__(self):
        self.indices = count(9, 6)

    def row(self, role, pair, first=None):
        return check.R.step(role, pair, next(self.indices) if first is None else first)

    def alternatives(self, tag, pairs):
        first = next(self.indices)
        return tuple(self.row(f"{tag} {i}", pair, first) for i, pair in enumerate(pairs))


def open_from_seed(writer):
    t = Tape()
    double = writer.row("seed double", (1, 2))
    t.pay(double)
    stock = [tuple(range(3, 9)), double.output]
    triples = []
    for j in range(9):
        left, right = stock[-2:]
        stock[-2:] = []
        for i in range(3):
            move = writer.row(f"stock {j+1}.{i+1}", (left[i], right[i]))
            t.pay(move)
            stock.append(move.output)
        triples.extend((left[3:], right[3:]))
    assert len(t.rows) == 28 and len(stock) == 11
    return t, stock, triples


def inputs(writer, stocks, triples):
    sources, choices, adapters = [], [], []
    for i, triple in enumerate(triples[:4]):
        zero, one = stocks[2*i:2*i+2]
        choices.append(writer.alternatives(f"leaf {i+1}", ((triple[0], zero[0]), (triple[1], one[0]))))
        sources.append((zero, one))
    for i, (zero, one) in enumerate(sources, 1):
        rows = (writer.row(f"leaf {i} F", (zero[1], one[1])),
                writer.row(f"leaf {i} T", (zero[2], one[2])),
                writer.row(f"leaf {i} D0", one[4:6]),
                writer.row(f"leaf {i} D1", zero[4:6]))
        adapters.extend(rows)
        sources[i-1] = rows[2].output, rows[3].output
    return tuple(choices), tuple(adapters), tuple(sources)


@dataclass(frozen=True)
class Assembly:
    branches: tuple
    named_J: tuple
    decoders: tuple
    reads: tuple
    renewed: tuple
    candidates: tuple
    receiver: tuple
    cyclic: bool


def contact_column(j, s, q, cyclic):
    return (j+s) % q if cyclic else s - int(j >= s)


def assembly(writer, tag, inputs, receiver, cyclic):
    left, right = inputs
    p, q = len(left), len(right)
    branches = []

    def split(source, label):
        pair = [writer.row(f"{tag}/{label} {i+1}", source[2*i:2*i+2]) for i in range(2)]
        branches.extend(pair)
        return pair[0].output, pair[1].output

    def terminals(source, number, label):
        if number == 1:
            return (source,)
        a, b = split(source, label)
        if number == 2:
            return a, b
        if number == 3:
            return a, *split(b, label+" B")
        assert number == 4
        return (*split(a, label+" A"), *split(b, label+" B"))

    cells = tuple(terminals(source, q, f"left {i}") for i, source in enumerate(left))
    senders = tuple(terminals(source, q-1, f"right {j}") for j, source in enumerate(right))
    indices = tuple(product(range(p), range(q)))

    def named_contact(i, j, s):
        column = contact_column(j, s, q, cyclic)
        slot = int(not cyclic and j < s)
        return cells[i][column][slot], senders[j][s-1][0]

    js = tuple(writer.alternatives(f"{tag}/J{s}", (named_contact(i, j, s) for i, j in indices))
               for s in range(1, q))
    decoders, issued = [], []
    for i, j in indices:
        cell = cells[i][j]
        d = writer.row(f"{tag}/decode {i}{j} first double", cell[2:4])
        e = writer.row(f"{tag}/decode {i}{j} second double", cell[4:6])
        k = writer.row(f"{tag}/decode {i}{j} cross", (d.output[0], e.output[0]))
        decoders.extend((d, e, k))
        issued.append(k.output)

    reads = writer.alternatives(f"{tag}/report", ((group[5], receiver[0]) for group in issued))
    renew = tuple(writer.row(f"{tag}/renew {i}{j}", group[2:4])
                  for (i, j), group in zip(indices, issued, strict=True))
    return Assembly(tuple(branches), js, tuple(decoders), reads, renew,
                    tuple(row.output for row in renew), receiver, cyclic)


def reports(tape, plan, inputs, held=0, price=False):
    a, b = inputs
    q = len(plan.named_J) + 1
    wanted = a*q + b
    current = tape.copy()
    for birth in plan.branches:
        current.pay(birth)
    js = []
    for index, options in enumerate(plan.named_J, 1):
        menu = read_menu(current, [row.pair for row in options])
        assert [i for i, verdict in enumerate(menu) if verdict == "legal"] == [wanted]
        if not plan.cyclic:
            assert "absent" not in menu
        if index != held:
            current.pay(options[wanted])
        js.append({"index": index, "options": [row.pair for row in options], "statuses": menu,
                   "paid": None if index == held else options[wanted].pair})

    for birth in plan.decoders:
        current.pay(birth)
    options = plan.reads
    final = read_menu(current, [row.pair for row in options])
    eligibility = [wanted] if not held else sorted((wanted, a*q + contact_column(b, held, q, plan.cyclic)))
    assert "absent" not in final
    assert [i for i, verdict in enumerate(final) if verdict == "legal"] == eligibility
    audit = {"before_report": len(current.rows), "total_names": len(current.live),
             "preparatory_J_cuts": js, "named_report_pairs": [row.pair for row in options],
             "permitted_reports": eligibility}
    if price:
        width, chance = draw_price(current, options[wanted].pair)
        audit.update(acting_width=width, actual_report_price=str(chance))
    return current, audit


def read_menu(tape, pairs):
    if isinstance(tape, LiteralTape):
        return tape.offers(pairs)
    return [tape.status(pair) for pair in pairs]


def inspect_raw(tape, pairs):
    query = check.RAW.MissingQuery(tape.rows)
    exact = [query.offered(pair) for pair in pairs]
    assert exact == [status == "legal" for status in read_menu(tape, pairs)]
    return {"pairs": pairs, "offered": exact}


def pay_report(tape, plan, value, held=0):
    paid = tape.copy()
    paid.pay(plan.reads[value])
    for birth in plan.renewed:
        paid.pay(birth)
    expected = {value}
    if held:
        a, b = divmod(value, 4)
        expected.add(4*a + contact_column(b, held, 4, plan.cyclic))
    menu = read_menu(paid, [(source[0], plan.receiver[1]) for source in plan.candidates])
    surviving = tuple(i for i, status in enumerate(menu) if status == "legal")
    assert set(surviving) == expected and all(set(g) <= paid.live for g in plan.candidates)
    return paid, surviving


def validate_literal_omission(original, changed, held_row):
    assert changed.rows == [row for row in original.rows if row != held_row]


def run_word(bits, raw=False, omissions=False, cyclic=False, strict=False, price=False):
    writer = Writer()
    tape, stock, triples = open_from_seed(writer)
    choices, adapters, sources = inputs(writer, stock, triples)
    for selected, options in zip(bits, choices, strict=True):
        assert [tape.status(row.pair) for row in options] == ["legal", "legal"]
        tape.pay(options[selected])
        assert tape.status(options[1-selected].pair) == "refused"
    for birth in adapters:
        tape.pay(birth)
    assert len(tape.rows) == 48
    children, leaves = [], []
    for i, pair in enumerate((bits[:2], bits[2:])):
        node = assembly(writer, f"child {i+1}", sources[2*i:2*i+2], stock[8+i], cyclic)
        stage, report = reports(tape, node, pair)
        value = 2*pair[0] + pair[1]
        tape, surviving = pay_report(stage, node, value)
        children.append({**report, "actually_paid": value, "renewed_candidates": node.candidates,
                         "active_after_renewal": surviving})
        leaves.append(node.candidates)
    assert len(tape.rows) == 92
    tape = LiteralTape(tape.rows, tape.live, strict=strict)

    top = assembly(writer, "parent", leaves, stock[10], cyclic)
    inputs_at_top = 2*bits[0] + bits[1], 2*bits[2] + bits[3]
    value = 4*inputs_at_top[0] + inputs_at_top[1]
    report_cut, report = reports(tape, top, inputs_at_top, price=price and not any(bits))
    assert len(report_cut.rows) == 183
    completed, surviving = pay_report(report_cut, top, value)
    assert len(completed.rows) == 200
    result = {"children": children, "final": report, "actual_report": value,
              "continued_candidate": surviving,
              "all_named_payments": check.serial(completed.rows)}
    if raw:
        check_indices = (value, 0 if value else 15)
        result["raw_final_agreement"] = inspect_raw(report_cut, [top.reads[i].pair for i in check_indices])
    if omissions:
        held_rows = []
        for s in (1, 2, 3):
            held_cut, held_report = reports(tape, top, inputs_at_top, s)
            renewed, live = pay_report(held_cut, top, value, s)
            validate_literal_omission(completed, renewed, top.named_J[s-1][value])

            other, = set(held_report["permitted_reports"]) - {value}
            first = top.reads[value]
            second = writer.row("other vote using a distinct receiver name", (top.reads[other].pair[0], top.receiver[1]))
            for sequence in ((first, second), (second, first)):
                trial = held_cut.copy()
                for birth in sequence:
                    assert trial.status(birth.pair) == "legal", (s, birth)
                    trial.pay(birth)
            held_rows.append({"only_withheld": top.named_J[s-1][value].pair, "nominal_J_index": s,
                              "held_menu": held_report, "renewed_both_possible": live,
                              "two_distinct_receiver_pairs_work_in_both_orders": [first.pair, second.pair]})
        result["single_J_omissions"] = held_rows
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--raw", action="store_true", help="cross-check the winner and one refusal with the unmodified raw evaluator")
    parser.add_argument("--cyclic", action="store_true", help="use the older cyclic contact assignment")
    parser.add_argument("--strict", action="store_true", help="check every suffix payment separately by raw SAT")
    parser.add_argument("--price", action="store_true", help="count the full winning payer menu on the baseline")
    config = parser.parse_args()
    cases = list(bits for bits in product((0, 1), repeat=4) if sum(bits) <= 1)
    if config.pilot:
        cases = cases[:1]
    receipts = {}
    for bits in cases:
        name = "".join(map(str, bits))
        receipts[name] = run_word(bits, raw=config.raw, omissions=not any(bits) and not config.pilot,
                                  cyclic=config.cyclic, strict=config.strict, price=config.price)
    reference = receipts["0000"]["final"]["named_report_pairs"]
    for name, row in receipts.items():
        assert row["final"]["named_report_pairs"] == reference
        assert row["final"]["permitted_reports"] == [int(name, 2)]
    print(json.dumps({"cyclic": config.cyclic, "cases": receipts}, indent=2))


if __name__ == "__main__":
    main()
