"""Exact signed witnesses in the coloring formula for the frozen separate-part grade."""

from collections import Counter
from itertools import combinations
from pathlib import Path
from threading import Timer
from time import monotonic
import sys

from pysat.solvers import Glucose4, Minisat22

from connectivity import GrowthConnections

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "grading"))
from parts import ORIGINALS, PAIR_WORDS, Tape, aligned_join, cnf, conditional_join, connected, digest, isolated_replay, pins, read_words, require


REGIMES = {
    "primary_output_binding": ("shared_and_measured", False),
    "measured_contribution_product": ("shared_and_measured", True),
    "full_shared_original_output_binding": ("all_original", False),
}


class Encoding:
    def __init__(self, tape, pair, axes, missing, regime):
        self.tape = tape
        self.pair = tuple(pair)
        self.axes = tuple(axes)
        self.missing = tuple(missing)
        self.scope, self.product = REGIMES[regime]
        self.graph = GrowthConnections(tape)
        self.variables = 0
        self.clauses = []
        ages = range(1, tape.a0)
        self.select = [[self.var() for _ in ages] for _ in pair]
        self.names = [[self.var() for _ in range(tape.width)] for _ in pair]
        self.states = [[self.var() for _ in range(tape.width)] for _ in range(6)]
        self.eligibility()
        self.alignment()

    def var(self):
        self.variables += 1
        return self.variables

    def add(self, *literals):
        self.clauses.append(tuple(literals))

    def equivalent_or(self, result, members):
        members = tuple(members)
        self.add(-result, *members)
        for other in members:
            self.add(-other, result)

    def equal_if(self, conditions, x, y):
        prefix = tuple(-v for v in conditions)
        self.add(*prefix, -x, y)
        self.add(*prefix, x, -y)

    def write(self, state, knot, omitted=None):
        variables = [self.states[state][v] for v in knot]
        prefix = () if omitted is None else (omitted,)
        self.add(*prefix, *variables)
        self.add(*prefix, *(-v for v in variables))

    def pin(self, state, name, value, condition=None):
        v = self.states[state][name]
        self.add(*(() if condition is None else (-condition,)), v if value == "1" else -v)

    def eligibility(self):
        t = self.tape
        for left, right in zip(*self.select, strict=True):
            self.add(-left, -right)
        for side, endpoint in enumerate(self.pair):
            selected = self.select[side]
            available = self.graph.available(endpoint)
            self.add(selected[t.born[endpoint] - 1])
            for age in range(1, t.a0):
                v = selected[age - 1]
                if age not in available:
                    self.add(-v)
                for name in t.knots[age]:
                    if name in t.born and t.born[name] != age:
                        self.add(-v, selected[t.born[name] - 1])
                if t.payers[age] not in t.lower_payers:
                    self.add(-v, *(selected[d - 1] for d in t.donors[age]))
            for name, present in enumerate(self.names[side]):
                self.equivalent_or(present, (selected[age - 1] for age in range(1, t.a0) if name in t.knots[age]))
        for name in t.born:
            self.add(-self.names[0][name], -self.names[1][name])
        for law in t.knots[1:t.a0]:
            upper = [v for v in law if v in t.born]
            for a, b in combinations(upper, 2):
                self.add(-self.names[0][a], -self.names[1][b])
                self.add(-self.names[0][b], -self.names[1][a])

    def alignment(self):
        t = self.tape
        other, = set(t.closing) - set(self.pair)
        for i in range(6):
            for law in t.base:
                self.write(i, law)
            for age in range(1, t.a0):
                self.write(i, t.knots[age], None if i < 4 else self.select[i - 4][age - 1])
            if i < 4:
                for v, bit in zip(self.pair, PAIR_WORDS[i], strict=True):
                    self.pin(i, v, bit)
            else:
                self.write(i, t.closing)
                for v, bit in zip(self.axes, self.missing[0], strict=True):
                    self.pin(i, v, bit)
        # The loss in the preclose roster must occupy the equal pair matching
        # the third. The other three full-state copies then survive the close.
        third = self.states[0][other]
        for v, bit in zip(self.axes, self.missing[0], strict=True):
            self.pin(0, v, bit, -third)
            self.pin(3, v, bit, third)
        private_measured = [[], []]
        for v in range(t.width):
            left, right = self.names[0][v], self.names[1][v]
            unconditional = v == other or (self.scope == "all_original" and v in ORIGINALS)
            for i in range(1, 6):
                a, b = self.states[0][v], self.states[i][v]
                if unconditional:
                    self.equal_if((), a, b)
                else:
                    self.equal_if((left, right), a, b)
                    if v in self.axes:
                        self.equal_if((-left, -right), a, b)
            if not self.product or v not in self.axes or unconditional:
                continue
            for side, (one, two) in enumerate(((left, right), (right, left))):
                # Exactly the frozen private measured contribution of this side.
                private = self.var()
                self.add(-private, one)
                self.add(-private, -two)
                self.add(-one, two, private)
                private_measured[side].append(private)
                matches = ((0, 1), (2, 3)) if side == 0 else ((0, 2), (1, 3))
                for i, j in matches:
                    self.equal_if((private,), self.states[i][v], self.states[j][v])
        if self.product:
            for required in private_measured:
                self.add(*required)

    def chosen(self, model):
        truth = set(model)
        return tuple(tuple(age for age, v in enumerate(row, 1) if v in truth) for row in self.select)


def core_block(encoding, side, chosen, failure):
    """A core forcing an omitted actual NAE law stays invalid whenever its names are present."""
    t = encoding.tape
    age = failure["birth"]
    lost = tuple(failure["first_missing_triple"])
    retained = tuple(i for i in chosen if i <= age)
    origin = t.knots.index(lost)
    require(0 < origin <= age and origin not in retained, "Native counterexample was not an unwritten actual law")
    support = {t.born[v] for v in lost if v in t.born}
    require(support <= set(retained), "Counterexample mentions an absent grown name")
    assumptions = [t.width + i for i in retained]
    clauses = cnf(t.base) + [[lit] for lit in pins(lost, "000")]
    for i in retained:
        clauses.extend([-(t.width + i), *row] for row in cnf((t.knots[i],)))
    with Minisat22(bootstrap_with=clauses) as s:
        require(not s.solve(assumptions=assumptions), "The frozen native failure could not be certified")
        core = sorted(lit - t.width for lit in s.get_core() or ())
    selectors = encoding.select[side]
    clause = tuple([-selectors[i - 1] for i in sorted(support | set(core))] + [selectors[origin - 1]])
    return clause, {"color": side, "kind": "native", "missing_name_triple": lost, "original_birth": origin,
                    "at_birth": age, "equality_core": core, "visibility_introductions": sorted(support)}


def live_solve(board, seconds):
    if seconds <= 0:
        return None
    timer = Timer(seconds, board.interrupt)
    timer.daemon = True
    timer.start()
    try:
        return board.solve_limited(expect_interrupt=True)
    finally:
        timer.cancel()
        timer.join()
        board.clear_interrupt()


def supplemental_pair(tape, pair, axes, missing, regime, seconds, max_models=100_000):
    start = monotonic()
    deadline = start + seconds
    early = conditional_join(tape, *pair)
    if not early["passes"]:
        return {"status": "exhausted", "pair": pair, "regime": regime, "early_prior_or_projection": early,
                "seconds": monotonic() - start}
    e = Encoding(tape, pair, axes, missing, regime)
    initial_hash = digest(e.clauses)
    count = Counter()
    lemmas = []
    final = {}
    learned = set()
    with Glucose4(bootstrap_with=e.clauses) as board:
        def learn(clause):
            clause = tuple(clause)
            if clause not in learned:
                learned.add(clause)
                board.add_clause(clause)
                e.clauses.append(clause)

        for _ in range(max_models):
            answer = live_solve(board, deadline - monotonic())
            if answer is None:
                final = {"status": "unresolved", "reason": "elapsed_limit"}
                break
            if answer is False:
                from proof_check import negative_certificate
                proof = negative_certificate(e.clauses, seconds=max(0., deadline - monotonic()))
                certified = proof["negative"]
                final = {"status": "exhausted" if certified else "unresolved", "negative": proof}
                break
            chosen = e.chosen(board.get_model())
            count["candidate_colorings"] += 1
            connected_all = True
            for side, component in enumerate(chosen):
                clauses = e.graph.cut(component, pair[side], e.select[side])
                if clauses:
                    connected_all = False
                    for clause in clauses:
                        learn(clause)
                    count["disconnected_selections"] += 1
                    lemmas.append({"kind": "connectivity", "color": side, "selected": component,
                                   "clauses": clauses})
            if not connected_all:
                continue
            require(all(connected(tape, s, v) for s, v in zip(chosen, pair, strict=True)),
                    "The native and supplemental connectivity tests disagree")
            copies = [isolated_replay(tape, selected) for selected in chosen]
            legal = True
            for side, result in enumerate(copies):
                if not result["passes"]:
                    require(result["first"]["reason"] == "whole_stage_gate", "Coloring encoding lost payer or chronology")
                    clause, explanation = core_block(e, side, chosen[side], result["first"])
                    learn(clause)
                    lemmas.append({**explanation, "clause": clause})
                    count["native_cores"] += 1
                    legal = False
            if legal:
                witness = aligned_join(tape, tuple(pair), tuple(axes), tuple(missing), chosen,
                                       e.scope, 1_000_000, contribution_product=e.product)
                if witness["status"] == "unresolved_conflict_budget":
                    final = {"status": "unresolved", "reason": "positive_replay_budget"}
                    break
                require(witness["status"] == "aligned", "The fixed-selector original witness check disagrees")
                withdrawals = []
                for part in chosen:
                    keep = tuple(i for i in range(1, tape.a0 + 1) if i not in part)
                    stage = tape.base + tuple(tape.knots[i] for i in keep)
                    words = read_words(stage, tuple(axes))
                    require(set(missing) <= set(words), "A signed withdrawal failed the original frozen check")
                    withdrawals.append({"omitted": part, "words": words,
                                        "paid_sensitivity": isolated_replay(tape, keep, include_receipt=False)})
                final = {"status": "verified_new", "parts": chosen, "paid_isolates": copies,
                         "witness": witness, "withdrawals": withdrawals,
                         "full_fixed_ambient_sensitivity": aligned_join(tape, tuple(pair), tuple(axes), tuple(missing), chosen,
                                                                       "all_ambient", 60_000, contribution_product=e.product)}
                break
        else:
            final = {"status": "unresolved", "reason": "model_limit"}
    return {**final, "pair": pair, "regime": regime, "counts": dict(count), "lemmas": lemmas,
            "variables": e.variables, "initial_cnf_sha256": initial_hash, "final_cnf_sha256": digest(e.clauses),
            "final_clause_count": len(e.clauses), "seconds": monotonic() - start}
