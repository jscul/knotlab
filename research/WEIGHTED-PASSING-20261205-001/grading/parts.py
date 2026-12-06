"""Bounded exact search for separately formed actual histories at a recorded join."""

from collections import Counter, deque
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
import sys

from pysat.solvers import Glucose4, Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research/GROWN-RECURSION-20261205-001R/independent"))
from grown_census import cnf, history, pins, witness, word
from grown_controls import native_gate
from grown_inputs import digest, require


ORIGINALS = frozenset(range(27))
HALF = tuple(f"0{i:03b}" for i in range(8))
FLIP = str.maketrans("01", "10")
PAIR_WORDS = ("00", "01", "10", "11")


@dataclass(frozen=True)
class Limits:
    models_per_pair: int = 384
    conflicts_per_query: int = 60000
    interface: str = "shared_and_measured"


class Tape:
    """Verify the real ordered roster, every paid event and the names presently available."""

    def __init__(self, base, events):
        self.base = tuple(map(tuple, base))
        self.events = tuple(events)
        self.stage, self.born = history(self.base, self.events, digest)
        require(self.events and len(self.events) + len(self.base) == len(self.stage), "A graded hit needs its actual accepted prefix")
        self.knots = (None,) + tuple(tuple(e["knot"]) for e in self.events)
        self.width = max(self.born, default=26) + 1
        self.payers = (None,) + tuple(tuple(e["held_pair"]) for e in self.events)
        self.lower_payers = frozenset(p for law in self.base for p in combinations(law, 2))
        self.introduced = {b for b in self.born.values()}
        base_count = len(self.base)
        self.donors = (None,) + tuple(tuple(i - base_count + 1 for i in e["payer_roster_indices"] if i >= base_count) for e in self.events)
        self.a0 = len(self.events)
        self.closing = self.knots[-1]
        self.before = self.stage[:-1]

    def stage_at(self, age):
        return self.stage[:len(self.base) + age]

    def before_law_is_faithful(self):
        """Certify every real prefix from the exact terminal gate and prior equal witnesses."""
        gate = native_gate(self.stage)
        require(gate["passes"], "The alleged accepted history fails native whole-stage legality")
        equal_old = []
        with Glucose4(bootstrap_with=cnf(self.base)) as board:
            for age in range(1, self.a0 + 1):
                law = self.knots[age]
                if age not in self.introduced:
                    require(board.solve(assumptions=pins(law, "000")), "An old-name written knot was already constrained as if written")
                    equal_old.append(age)
                for clause in cnf((law,)):
                    board.add_clause(clause)
        return {"terminal_gate": gate, "old_name_equal_predecessor_births": equal_old,
                "checked_all_actual_ternary_prefixes": True}


def read_words(stage, axes):
    with Glucose4(bootstrap_with=cnf(stage)) as board:
        half = tuple(w for w in HALF if board.solve(assumptions=pins(axes, w)))
    return half + tuple(w.translate(FLIP) for w in reversed(half))


def conditional_join(tape, a, b):
    """Reject earlier co-use or a universally absent pair under the held third."""
    pair = (a, b)
    prior_joint = [age for age in range(1, tape.a0) if set(pair) <= set(tape.knots[age])]
    if prior_joint:
        return {"passes": False, "earlier_joint_use": prior_joint, "outputs": pair}
    current_third, = set(tape.closing) - set(pair)
    with Glucose4(bootstrap_with=cnf(tape.before)) as prior:
        possible = tuple(w for w in PAIR_WORDS if prior.solve(assumptions=pins((current_third,), "0") + pins(pair, w)))
    return {"passes": possible == PAIR_WORDS, "outputs": pair, "other_closing_operand": current_third,
            "projected_pairs_at_third_zero_before_any_interface_restriction": possible}


def complete_carrier(tape, v):
    grown, ages = {v}, set()
    pending = True
    while pending:
        adjacent = {b for b in range(1, tape.a0) if grown.intersection(tape.knots[b])}
        pending = adjacent != ages
        ages = adjacent
        grown.update(w for b in ages for w in tape.knots[b] if w not in ORIGINALS)
    return {"grown": sorted(grown), "ages": sorted(ages)}


def connected(tape, selected, operand):
    """Keep actual grown incidences and potential real same-payer ancestry to the operand."""
    return reachable(tape, selected, operand) == set(selected)


def reachable(tape, selected, operand):
    adjacency = {n: set() for n in selected}
    incident = {}
    for age in selected:
        for v in tape.knots[age]:
            if v not in ORIGINALS:
                incident.setdefault(v, []).append(age)
        # The original lower assumptions already fund this pair when it is held there.
        # An otherwise disconnected all-original knot earns its place by providing
        # an earlier actual donor of a same-pair payment used by a retained birth.
        if tape.payers[age] not in tape.lower_payers:
            for e in tape.donors[age]:
                if e in adjacency:
                    adjacency[age].add(e)
                    adjacency[e].add(age)
    for links in incident.values():
        first, *remaining = links
        adjacency[first].update(remaining)
        for e in remaining:
            adjacency[e].add(first)
    start = tape.born[operand]
    given, waiting = {start}, deque([start])
    while waiting:
        site = waiting.popleft()
        for other in adjacency[site] - given:
            given.add(other)
            waiting.append(other)
    return given


def equal_words(kept, actual, visible):
    """All other required words persist from the independently certified actual prefix."""
    absent_required = [law for law in actual if law not in kept and set(law) <= visible]
    with Glucose4(bootstrap_with=cnf(kept)) as board:
        for law in absent_required:
            if not board.solve(assumptions=pins(law, "000")):
                return {"passes": False, "first_missing_triple": law, "missing_words": ("000", "111")}
    return {"passes": True, "unwritten_equal_words_checked_up_to_complement": len(absent_required)}


def isolated_replay(tape, selected, *, include_receipt=True):
    """Check the registered isolated literal replay with exactly the drawn pair and third type."""
    kept = list(tape.base)
    visible = set(ORIGINALS)
    receipts = []
    for age in selected:
        event = tape.events[age-1]
        law, payer, third = tape.knots[age], tape.payers[age], event["third"]
        given = [i for i, k in enumerate(kept) if set(payer) < set(k)]
        intended_fresh = age in tape.introduced
        typed = (third not in visible) == intended_fresh and set(law) - visible <= {third}
        if not given or not typed:
            return {"passes": False, "first": {"birth": age, "knot": law, "payer": payer, "held": bool(given),
                                                 "third": third, "actual_third_was_fresh": intended_fresh,
                                                 "still_fresh": third not in visible, "reason": "missing_exact_payer" if not given else "changed_third_type"},
                    "paid_prefix": receipts}
        kept.append(law)
        visible.update(law)
        gate = equal_words(kept, tape.stage_at(age), visible)
        if not gate["passes"]:
            return {"passes": False, "first": {"birth": age, "knot": law, "payer": payer, "reason": "whole_stage_gate", **gate},
                    "paid_prefix": receipts}
        if include_receipt:
            receipts.append({"birth": age, "knot": law, "payer": payer, "held_indices_in_isolated_roster": given,
                             "fresh_at_real_and_isolated_birth": intended_fresh, "stage_sha256": digest(kept), "gate": gate})
    return {"passes": True, "paid_prefix": receipts, "whole_stage_sha256": digest(kept), "original_interface": sorted(visible & ORIGINALS),
            "participating_original_names": sorted({v for age in selected for v in tape.knots[age] if v in ORIGINALS}),
            "grown_names": sorted(visible - ORIGINALS), "isolated_names_in_birth_order": list(range(27)) + sorted(visible - ORIGINALS)}


def interface_names(tape, pair, axes, selected, scope):
    sets = [{v for age in chosen for v in tape.knots[age]} for chosen in selected]
    left, right = sets
    shared = left & right
    outside = set(axes) - (left | right)
    other_writer = set(tape.closing) - set(pair)
    base = shared | outside | other_writer
    if scope == "all_original":
        base.update(ORIGINALS)
    elif scope == "all_ambient":
        base.update(set(range(tape.width)) - (left ^ right))
    elif scope != "shared_and_measured":
        raise ValueError("Unknown common fixed interface for the separate-part comparison")
    require(not set(pair) & base, "One output is fixed in the proposed Cartesian comparison")
    return tuple(sorted(base))


def aligned_join(tape, pair, axes, missing, selected, scope, conflicts, *, contribution_product=True):
    """Align the observed lost word, four output pairs and both withdrawals to one interface."""
    fixed = interface_names(tape, pair, axes, selected, scope)
    other, = set(tape.closing) - set(pair)
    left, right = (set(v for age in ages for v in tape.knots[age]) for ages in selected)
    measured_private = tuple(tuple(v for v in axes if v in private and v not in fixed) for private in (left - right, right - left))
    if contribution_product and not all(measured_private):
        return {"status": "no_measured_contribution_from_each_part", "scope": scope, "fixed_names": fixed,
                "measured_private_names": measured_private}
    removed = [set(part) for part in selected]
    snapshots = [tape.before] * 4 + [tape.base + tuple(tape.knots[b] for b in range(1, tape.a0 + 1) if b not in gone) for gone in removed]
    unfinished = []
    for bit in "01":
        start = int(bit * 2, 2)
        data = []
        for i, stage in enumerate(snapshots):
            offset = i * tape.width
            shift = lambda lit: (1 if lit > 0 else -1) * (abs(lit) + offset)
            data.extend(tuple(shift(l) for l in row) for row in cnf(stage))
            here = pins(pair, PAIR_WORDS[i]) if i < 4 else []
            here += pins((other,), bit)
            if i == start or i >= 4:
                here += pins(axes, missing[0])
            data.extend((shift(l),) for l in here)
            if i:
                for v in fixed:
                    current, shifted = v + 1, shift(v + 1)
                    data.extend(((-current, shifted), (current, -shifted)))
        if contribution_product:
            # Keep a part's complete measured contribution fixed whenever its own
            # selected port value agrees, independently of the other part's value.
            for side, local in enumerate(measured_private):
                for a, b in (((0, 1), (2, 3)) if side == 0 else ((0, 2), (1, 3))):
                    for v in local:
                        left_lit, right_lit = a * tape.width + v + 1, b * tape.width + v + 1
                        data.extend(((-left_lit, right_lit), (left_lit, -right_lit)))
        with Minisat22(bootstrap_with=data) as board:
            board.conf_budget(conflicts)
            status = board.solve_limited()
            if status is None:
                unfinished.append(bit)
                continue
            if not status:
                continue
            values = witness(board, len(snapshots) * tape.width)
        mask = (1 << tape.width) - 1
        states = tuple((values >> (i * tape.width)) & mask for i in range(len(snapshots)))
        background = word(states[start], fixed)
        require(all(word(s, fixed) == background for s in states) and word(states[start], axes) == missing[0]
                and all(word(s, axes) == missing[0] for s in states[4:]), "The six-copy certificate does not align the observed lost word and both withdrawals")
        require(all(all(word(s, law) not in ("000", "111") for law in roster) for s, roster in zip(states, snapshots, strict=True))
                and tuple(word(s, pair) for s in states[:4]) == PAIR_WORDS,
                "A stored witness violates its actual retained knot or output assignment")
        with Glucose4(bootstrap_with=cnf(tape.stage)) as intact:
            compatible = tuple(w for w in PAIR_WORDS if intact.solve(assumptions=pins(fixed, background) + pins(pair, w)))
        require(compatible == tuple(w for w in PAIR_WORDS if w != bit * 2), "The kept closing law does not couple the output pairs under their exact common interface")
        def describes(s):
            return {"full_state_hex": hex(s), "output_pair": word(s, pair), "measured_word": word(s, axes),
                    "complement_hex": hex(s ^ mask), "complement_measured_word": word(s ^ mask, axes)}
        return {"status": "aligned", "scope": scope, "fixed_names": fixed, "fixed_word": background,
                "measured_private_names": measured_private, "product_of_measured_contributions": contribution_product,
                "complement_fixed_word": background.translate(FLIP), "third_value": bit,
                "joined_pair_with_actual_lost_word": PAIR_WORDS[start], "before_witnesses_by_output": dict(zip(PAIR_WORDS, map(describes, states[:4]), strict=True)),
                "coupled_outputs_after": compatible, "withdrawal_witnesses_at_same_interface": list(map(describes, states[4:]))}
    return {"status": "unresolved_conflict_budget", "unfinished_third_values": unfinished, "fixed_names": fixed, "scope": scope} if unfinished else {
        "status": "no_aligned_interface", "fixed_names": fixed, "scope": scope}


class ColoredHistory:
    """SAT encodes exact funding and two independent logical withdrawal witnesses."""

    def __init__(self, tape, pair, axes, target, reachable_ages):
        self.n = tape.a0 - 1
        self.tape = tape
        self.selectors = tuple(tuple(2 * j + c + 1 for j in range(self.n)) for c in (0, 1))
        color = lambda side, age: self.selectors[side][age - 1]
        clauses = [(-a, -b) for a, b in zip(*self.selectors, strict=True)]
        for side, endpoint in enumerate(pair):
            clauses.append((color(side, tape.born[endpoint]),))
            # Removing events cannot create a connection to the output that did
            # not exist with the complete actual preclose incidence and funding.
            clauses.extend((-color(side, age),) for age in range(1, tape.a0) if age not in reachable_ages[side])
        for age in range(1, tape.a0):
            grown = tuple(w for w in tape.knots[age] if w not in ORIGINALS)
            for v, w in combinations(grown, 2):
                a, b = tape.born[v], tape.born[w]
                clauses.extend(((-color(0, a), -color(1, b)), (-color(1, a), -color(0, b))))
            for side in (0, 1):
                step = color(side, age)
                clauses.extend((-step, color(side, tape.born[v])) for v in grown if tape.born[v] != age)
                if tape.payers[age] not in tape.lower_payers:
                    clauses.append((-step, *(color(side, earlier) for earlier in tape.donors[age])))
        for side in (0, 1):
            # Each copy is a complete real assignment in the after-stage on the
            # first lost word. The other follows by global complementation.
            offset = 2 * self.n + side * tape.width
            branch = lambda lit: (1 if lit > 0 else -1) * (abs(lit) + offset)
            clauses.extend(tuple(branch(l) for l in c) for c in cnf(tape.base + (tape.closing,)))
            clauses.extend((branch(l),) for l in pins(axes, target))
            for age in range(1, tape.a0):
                clauses.extend((color(side, age), *(branch(l) for l in c)) for c in cnf((tape.knots[age],)))
        self.sat = Minisat22(bootstrap_with=clauses)

    def find(self, maximum_conflicts, assumptions=()):
        self.sat.conf_budget(maximum_conflicts)
        answer = self.sat.solve_limited(assumptions=list(assumptions))
        if answer is not True:
            return answer, None
        current = set(self.sat.get_model())
        chosen = tuple(tuple(age for age, k in enumerate(line, 1) if k in current) for line in self.selectors)
        return True, chosen

    def fixed_carriers(self, carriers):
        return [self.selectors[side][e - 1] for side, row in enumerate(carriers) for e in row["ages"]]

    def exclude(self, sets):
        by_side = [set(selected) for selected in sets]
        self.sat.add_clause([-i if age in by_side[side] else i for side, line in enumerate(self.selectors) for age, i in enumerate(line, 1)])

    def exclude_failed_prefix(self, side, selected, age):
        known = set(selected)
        keys = self.selectors[side][:age]
        self.sat.add_clause([-i if b in known else i for b, i in enumerate(keys, 1)])

    def close(self):
        self.sat.delete()


def search(tape, pair, axes, missing, limits, *, contribution_product=False):
    connection = conditional_join(tape, *pair)
    if not connection["passes"]:
        return {"outputs": pair, "status": "exhausted", "conditional_join": connection, "tested": 0}
    carriers = [complete_carrier(tape, w) for w in pair]
    available = [reachable(tape, range(1, tape.a0), w) for w in pair]
    measured = tuple(tuple(sorted((set(axes) - (set(tape.closing) - set(pair))) & {v for e in side for v in tape.knots[e]})) for side in available)
    if contribution_product and not all(measured):
        return {"outputs": pair, "status": "exhausted", "conditional_join": connection, "complete_carriers": carriers,
                "tested": 0, "no_possible_measured_contribution": measured, "relaxed_forming_event_counts": [len(s) for s in available]}
    work, rejected, one_example = 0, Counter(), {}
    solver = ColoredHistory(tape, pair, axes, missing[0], available)
    complete = set(carriers[0]["grown"]).isdisjoint(carriers[1]["grown"])
    phase = "complete_carriers" if complete else "any_connected_subhistory"
    carrier_disposition = "shared_grown_names" if not complete else None
    proof = None
    try:
        while work < limits.models_per_pair:
            pinned = solver.fixed_carriers(carriers) if phase == "complete_carriers" else ()
            status, chosen = solver.find(limits.conflicts_per_query, pinned)
            if status is not True:
                if phase == "complete_carriers":
                    carrier_disposition = "no_legal_restoring_coloring" if status is False else "conflict_budget_reached"
                    phase = "any_connected_subhistory"
                    continue
                stop = "exhausted" if status is False else "unresolved_conflict_budget"
                break
            work += 1
            failures = []
            receipts = []
            for side, (selection, endpoint) in enumerate(zip(chosen, pair, strict=True)):
                if not connected(tape, selection, endpoint):
                    failures.append((side, "detached_from_output", None))
                    continue
                certificate = isolated_replay(tape, selection)
                receipts.append(certificate)
                if not certificate["passes"]:
                    failure = certificate["first"]
                    require(failure["reason"] == "whole_stage_gate", "A SAT-filtered selector violates its actual payer or naming constraint")
                    failures.append((side, failure["reason"], failure))
            if failures:
                for side, reason, observed in failures:
                    rejected[reason] += 1
                    one_example.setdefault(reason, {"selected_ages": chosen, "part": side, "first_failure": observed})
                    if observed:
                        solver.exclude_failed_prefix(side, chosen[side], observed["birth"])
                if any(f is None for _, _, f in failures):
                    solver.exclude(chosen)
                continue
            aligned = aligned_join(tape, pair, axes, missing, chosen, limits.interface, limits.conflicts_per_query,
                                   contribution_product=contribution_product)
            if aligned["status"] != "aligned":
                rejected[aligned["status"]] += 1
                one_example.setdefault(aligned["status"], {"selected_ages": chosen, "alignment": aligned})
                if aligned["status"] == "unresolved_conflict_budget":
                    stop = aligned["status"]
                    break
                solver.exclude(chosen)
                continue
            withdrawn = []
            for part in chosen:
                retained = tuple(b for b in range(1, tape.a0 + 1) if b not in part)
                after = tape.base + tuple(tape.knots[b] for b in retained)
                returned = read_words(after, axes)
                require(set(missing) <= set(returned), "The witnessed withdrawal does not restore the actual reading")
                sensitivity = isolated_replay(tape, retained, include_receipt=False)
                withdrawn.append({"omitted_ages": part, "actual_closing_retained_in_relation": tape.closing,
                                  "after_words": returned, "separate_exact_paid_replay": sensitivity})
            proof = {"parts": chosen, "independent_actual_paid_histories": receipts, "literal_withdrawals": withdrawn, "aligned_output_join": aligned,
                     "fixed_all_ambient_sensitivity_at_this_witness": aligned_join(tape, pair, axes, missing, chosen, "all_ambient",
                                                                                   limits.conflicts_per_query, contribution_product=contribution_product),
                     "found_during": phase}
            if phase == "complete_carriers":
                carrier_disposition = "verified_new"
            stop = "verified_new"
            break
        else:
            stop = "unresolved_model_budget"
    finally:
        solver.close()
    return {"outputs": pair, "status": stop, "conditional_join": connection, "tested": work,
            "complete_carriers": carriers, "carrier_search_outcome": carrier_disposition,
            "connected_candidate_births_before_color_constraints": [sorted(s) for s in available],
            "rejected_models": dict(rejected), "first_rejected_examples": one_example, "witness": proof}
