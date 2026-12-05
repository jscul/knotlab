"""Prefix-only selection and exact signed reads for the free-growth replication."""
from contextlib import ExitStack
from itertools import product
from pysat.solvers import Cadical195, Glucose4, Minisat22

N_ORIGINAL = 27
ORIGINAL_MASK = (1 << N_ORIGINAL) - 1


def clauses(stage):
    for knot in stage:
        positive = [v + 1 for v in knot]
        yield positive
        yield [-lit for lit in positive]


def pins(word, n=N_ORIGINAL):
    return [i + 1 if word & (1 << i) else -i - 1 for i in range(n)]


def literal(name, sign):
    return name + 1 if sign else -name - 1


def packed(sat, width):
    return sum(1 << (v - 1) for v in sat.get_model() if 0 < v <= width)


def allows(word, knot):
    a, b, c = ((word >> v) & 1 for v in knot)
    return a != b or a != c


def original_representatives(sat, limit):
    """Visit exactly the first feasible words with bit 26 zero, in numeric order."""
    found = []

    def visit(bit, word, assumptions):
        if not sat.solve(assumptions=assumptions):
            return
        if bit < 0:
            found.append(word)
            return
        visit(bit - 1, word, [*assumptions, -bit - 1])
        if len(found) < limit:
            visit(bit - 1, word | (1 << bit), [*assumptions, bit + 1])

    visit(N_ORIGINAL - 2, 0, [-N_ORIGINAL])
    assert 0 < len(found) <= limit and found == sorted(set(found))
    return found


def partner_pairs(stage, holder):
    return [tuple(v for v in law if v != holder) for law in stage if holder in law]


def unequal(pair):
    a, b = (v + 1 for v in pair)
    return [[a, b], [-a, -b]]


def checked_unsat(cnf):
    """Produce a compact original-formula DRUP proof and check every added clause."""
    with Glucose4(bootstrap_with=cnf, with_proof=True) as sat:
        assert not sat.solve()
        proof = sat.get_proof()
    if "0" not in proof:
        proof.append("0")
    with Minisat22(bootstrap_with=cnf) as checker:
        for line in proof:
            if line.startswith("d "):
                continue
            row = [int(v) for v in line.split()]
            assert row.pop() == 0
            assert not checker.propagate(assumptions=[-v for v in row])[0]
            checker.add_clause(row)
    return proof


def certify_selection(stage, word, holder):
    width = max(map(max, stage)) + 1
    laws = list(clauses(stage))
    pairs = partner_pairs(stage, holder)
    solo = [c for pair in pairs for c in unequal(pair)]
    signed = []
    with Cadical195(bootstrap_with=laws) as sat:
        for w in (word, ORIGINAL_MASK ^ word):
            states = []
            for sign in (0, 1):
                assert sat.solve(assumptions=[*pins(w), literal(holder, sign)])
                full = packed(sat, width)
                assert full & ORIGINAL_MASK == w and (full >> holder) & 1 == sign
                assert all(allows(full, law) for law in stage)
                states.append(hex(full))
            cnf = laws + [[v] for v in pins(w)] + solo
            signed.append({"original_word":w, "signed_states":states, "solo_unsat_drup":checked_unsat(cnf)})
    return {"holder":holder, "words":[word, ORIGINAL_MASK ^ word], "width":width,
            "incident_partner_pairs":pairs, "signed":signed}


def choose(stage, limit=64):
    width = max(map(max, stage)) + 1
    holders = sorted({v for knot in stage for v in knot if v >= N_ORIGINAL})
    laws = list(clauses(stage))
    receipt = {"first_feasible_representatives":[], "holders":holders, "examined":[],
               "ranked_keys_checked":0, "selected":None}
    # Turn on a holder's incident inequalities with one SAT assumption. All other
    # selectors can be false, so they impose no restrictions on that query.
    with ExitStack() as stack:
        direct = stack.enter_context(Cadical195(bootstrap_with=laws))
        solo = stack.enter_context(Cadical195(bootstrap_with=laws))
        for h in holders:
            switch = width + 1 + h
            for pair in partner_pairs(stage, h):
                for condition in unequal(pair):
                    solo.add_clause([-switch, *condition])
        words = original_representatives(direct, limit)
        receipt["first_feasible_representatives"] = words
        for w in words:
            fixed = pins(w)
            assert direct.solve(assumptions=fixed)
            reference = packed(direct, width)
            seen = {"original_word":w, "solo":0, "fixed_zero":0, "fixed_one":0}
            for h in holders:
                receipt["ranked_keys_checked"] += 1
                if solo.solve(assumptions=[*fixed, width + 1 + h]):
                    seen["solo"] |= 1 << h
                    continue
                s = (reference >> h) & 1
                if not direct.solve(assumptions=[*fixed, literal(h, 1 - s)]):
                    seen["fixed_one" if s else "fixed_zero"] |= 1 << h
                    continue
                receipt["selected"] = certify_selection(stage, w, h)
                break
            receipt["examined"].append({k:hex(v) if k != "original_word" else v for k,v in seen.items()})
            if receipt["selected"]:
                break
    return receipt


class SignedReader:
    """Four literal queries at each observed accepted prefix, with each witness retained."""
    def __init__(self, stage, birth, holder, words):
        self.sat = Cadical195(bootstrap_with=clauses(stage))
        self.width = max(map(max, stage)) + 1
        self.holder = holder
        self.words = tuple(words)
        self.rows = []
        self.outcome = None
        self.observe(birth)
        assert self.rows[0]["masks"] == [3, 3]

    def observe(self, birth):
        states = []
        for w in self.words:
            both = []
            for sign in (0, 1):
                if self.sat.solve(assumptions=[*pins(w), literal(self.holder, sign)]):
                    both.append(hex(packed(self.sat, self.width)))
                else:
                    both.append(None)
            states.append(both)
        masks = [sum(1 << s for s, x in enumerate(both) if x is not None) for both in states]
        assert masks in ([3, 3], [1, 2], [2, 1], [0, 0])
        self.rows.append({"birth":birth, "width":self.width, "masks":masks, "signed_states":states})
        self.outcome = None if masks == [3, 3] else "erased" if masks == [0, 0] else "resolved"

    def append(self, birth, law):
        assert self.outcome is None and birth == self.rows[-1]["birth"] + 1
        for c in clauses((law,)):
            self.sat.add_clause(c)
        self.width = max(self.width, max(law) + 1)
        self.observe(birth)
        return self.outcome is not None

    def close(self):
        self.sat.delete()


def closest_accepted(base, births, start, holder, words):
    """Exact number of different mixed port words before each actual accepted knot."""
    before = base + births[:start]
    with Cadical195(bootstrap_with=clauses(before)) as sat:
        rows = []
        best = None
        for birth, law in enumerate(births[start:], start + 1):
            masks = []
            for wi, w in enumerate(words):
                by_sign = []
                for sign in (0, 1):
                    signed = [*pins(w), literal(holder, sign)]
                    mask = 0
                    for bits in product((0, 1), repeat=3):
                        if sat.solve(assumptions=[*signed, *(literal(v,b) for v,b in zip(law,bits))]):
                            port = 4 * bits[0] + 2 * bits[1] + bits[2]
                            mask |= 1 << port
                    assert mask
                    by_sign.append(mask)
                    mixed = (mask & 126).bit_count()
                    key = mixed, birth, wi, sign
                    if best is None or key < best:
                        best = key
                masks.append(by_sign)
            assert all(masks[0][s] == int(f"{masks[1][1-s]:08b}"[::-1], 2) for s in (0, 1))
            rows.append({"birth":birth, "knot":law, "pre_masks":masks})
            for c in clauses((law,)):
                sat.add_clause(c)
    count, birth, wi, sign = best
    return {"words":words, "holder":holder, "scored_accepts":len(rows), "closest_positive_mixed_count":count,
            "tie_break":"absolute birth, target index, holder value", "first_attainment":rows[birth-start-1],
            "first_target_index":wi, "first_target_sign":sign, "rows":rows}
