"""Append-only fixed-original opposition of a held grown distinction."""

from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Glucose4, MinisatGH


ROOT = Path(__file__).resolve().parents[4]
FIXTURE = ROOT / (
    "artifacts/LOWER-AND-REPEAT-20261204-001/"
    "LOWER-AND-REPEAT-20261204-001-E001_two_tests/replication/followup.json"
)
FIXTURE_SHA256 = "ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511"
FIXTURE_SEED = 202612040900000
ORIGINAL_COUNT = 27
ORIGINAL_MASK = (1 << ORIGINAL_COUNT) - 1
RUP_FORMAT = "rup-additions-without-deletions"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    encoded = json.dumps(value, separators=(",", ":")).encode("ascii")
    return sha256(encoded).hexdigest()


def sorted_knot(row):
    law = tuple(row)
    require(len(law) == 3 and all(type(x) is int and x >= 0 for x in law) and len(set(law)) == 3,
            f"Expected three distinct nonnegative names, got {law!r}")
    return tuple(sorted(law))


def roster(stage, holder):
    laws = tuple(map(sorted_knot, stage))
    names = {x for law in laws for x in law}
    require(len(laws) == len(set(laws)) and names == set(range(len(names)))
            and type(holder) is int and ORIGINAL_COUNT <= holder < len(names),
            "Expected distinct laws on contiguous names and one held grown holder")
    return laws, len(names)


def arm_lit(name, arm):
    if name < ORIGINAL_COUNT:
        return name + 1
    # This numbering never depends on the stage's current width.
    return ORIGINAL_COUNT + 1 + 2 * (name - ORIGINAL_COUNT) + arm


def nae(literals):
    return [literals, [-v for v in literals]]


def twin_law(law):
    return [clause for arm in (0, 1) for clause in nae([arm_lit(x, arm) for x in law])]


def twin_formula(stage, holder):
    return [clause for law in stage for clause in twin_law(law)] + [[-arm_lit(holder, 0)], [arm_lit(holder, 1)]]


def law_mask(law):
    return sum(1 << x for x in law)


def read_model(solver, literals):
    model = solver.get_model()
    assigned = {abs(lit) for lit in model}
    require(all(lit in assigned for lit in literals), "The model omits a held distinction")
    positives = {lit for lit in model if lit > 0}
    return sum(1 << name for name, lit in enumerate(literals) if lit in positives)


def check_state(state, width, masks, holder, sign):
    require(state >= 0 and state.bit_length() <= width and ((state >> holder) & 1) == sign
            and all((state & law) not in (0, law) for law in masks), "The state fails its raw roster or holder sign")


def read_twin(solver, width, masks, holder):
    states = [read_model(solver, [arm_lit(x, arm) for x in range(width)]) for arm in (0, 1)]
    for sign, state in enumerate(states):
        check_state(state, width, masks, holder, sign)
    require(not ((states[0] ^ states[1]) & ORIGINAL_MASK), "The twin models disagree on an original distinction")
    return states


def verify_rup(formula, additions):
    require(isinstance(additions, list) and additions and additions[-1] == []
            and all(isinstance(clause, list) and all(type(x) is int and x != 0 for x in clause)
                    for clause in additions), "Expected RUP additions ending at the empty clause")
    with MinisatGH(bootstrap_with=formula) as checker:
        for index, clause in enumerate(additions):
            possible, _ = checker.propagate(assumptions=[-x for x in clause])
            require(not possible, f"RUP addition {index} has no unit-propagation conflict")
            if clause:
                checker.add_clause(clause)


def replay_proof(stage, certificate, holder=30):
    """Verify the saved clause additions against this literal twin formula."""
    laws, _ = roster(stage, holder)
    formula = twin_formula(laws, holder)
    additions = certificate["additions"]
    require(certificate["format"] == RUP_FORMAT and certificate["twin_cnf_sha256"] == digest(formula)
            and certificate["additions_sha256"] == digest(additions),
            "The opposition proof does not bind this formula and proof list")
    verify_rup(formula, additions)
    return True


def certify_determination(stage, holder):
    formula = twin_formula(stage, holder)
    with Glucose4(bootstrap_with=formula, with_proof=True) as prover:
        require(not prover.solve(), "The proof backend found an opposing completion")
        additions = []
        for line in prover.get_proof() or ():
            fields = line.split()
            if not fields or fields[0] in ("c", "d"):
                continue
            clause = list(map(int, fields))
            require(clause and clause[-1] == 0 and 0 not in clause[:-1], "Malformed proof line from Glucose4")
            additions.append(clause[:-1])
            if not additions[-1]:
                break
    # Glucose can detect a root conflict while loading the input and return
    # no trace. The same propagation checker proves the empty clause there.
    if not additions or additions[-1]:
        additions.append([])
    # Every retained addition is verified by reverse unit propagation.
    # Keeping previously proved clauses makes deletion lines unnecessary.
    verify_rup(formula, additions)
    return {"format": RUP_FORMAT, "twin_cnf_sha256": digest(formula), "twin_cnf_clauses": len(formula),
            "additions_sha256": digest(additions), "additions": additions}


class Reader:
    """Read every mark in one growing history, including the supplied start."""

    def __init__(self, stage, absolute_birth, holder=30):
        laws, width = roster(stage, holder)
        require(type(absolute_birth) is int and absolute_birth >= 0, "Expected a nonnegative starting birth number")
        self.holder = holder
        self.width = width
        self.rows = []
        self._laws = list(laws)
        self._written = set(laws)
        self._masks = list(map(law_mask, laws))
        self._twin = None
        self._single = None
        self._first_determination = None
        self._closed = False
        try:
            self._twin = MinisatGH(bootstrap_with=twin_formula(laws, holder))
            self._single = MinisatGH(bootstrap_with=[clause for law in laws for clause in nae([x + 1 for x in law])])
            self._mark(absolute_birth)
        except BaseException:
            self.close()
            raise

    def _mark(self, birth):
        states = read_twin(self._twin, self.width, self._masks, self.holder) if self._twin.solve() else None
        require(self._first_determination is None or states is None,
                "Opposition reappeared after a certified determination")
        singles = []
        for sign in (0, 1):
            lit = self.holder + 1
            require(self._single.solve(assumptions=[lit if sign else -lit]), "A holder sign has no one-copy state")
            state = read_model(self._single, tuple(range(1, self.width + 1)))
            check_state(state, self.width, self._masks, self.holder, sign)
            singles.append(hex(state))
        proof = None
        if states is None and self._first_determination is None:
            proof = certify_determination(self._laws, self.holder)
            self._first_determination = birth
        row = {
            "birth": birth, "width": self.width, "stage_sha256": digest(self._laws),
            "determined": states is None, "twin_states_hex": list(map(hex, states)) if states is not None else None,
            "single_states_hex": singles, "unsat_proof": proof,
        }
        self.rows.append(row)
        return row

    def append(self, birth, knot):
        require(not self._closed and type(birth) is int and birth == self.rows[-1]["birth"] + 1,
                "Expected the next chronological birth on an open reader")
        law = sorted_knot(knot)
        new_names = {x for x in law if x >= self.width}
        require(law not in self._written and (not new_names or new_names == {self.width}),
                "A new knot may add only the next fresh name and cannot repeat")
        try:
            self._twin.append_formula(twin_law(law))
            self._single.append_formula(nae([x + 1 for x in law]))
            self._laws.append(law)
            self._written.add(law)
            self._masks.append(law_mask(law))
            self.width += len(new_names)
            return self._mark(birth)
        except BaseException:
            self.close()
            raise

    def close(self):
        if not self._closed:
            if self._twin is not None:
                self._twin.delete()
            if self._single is not None:
                self._single.delete()
            self._closed = True


def residual(stage, holder=30):
    """Exhaust exactly the original words still admitting opposed completions."""
    laws, width = roster(stage, holder)
    masks = tuple(map(law_mask, laws))
    rows = {}
    with MinisatGH(bootstrap_with=twin_formula(laws, holder)) as solver:
        while solver.solve():
            states = read_twin(solver, width, masks, holder)
            word = states[0] & ORIGINAL_MASK
            require(word not in rows, "Original-word blocking did not remove its assignment")
            rows[word] = states
            solver.add_clause([-(x + 1) if word & (1 << x) else x + 1 for x in range(ORIGINAL_COUNT)])
    complement_pairs = []
    all_names = (1 << width) - 1
    for word, (left, right) in sorted(rows.items()):
        complement = word ^ ORIGINAL_MASK
        require(complement in rows, "A residual original word has no complementary word")
        if word < complement:
            check_state(all_names ^ right, width, masks, holder, 0)
            check_state(all_names ^ left, width, masks, holder, 1)
            complement_pairs.append([word, complement])
    output = [{"word": word, "twin_states_hex": list(map(hex, rows[word]))} for word in sorted(rows)]
    return {"width": width, "holder": holder, "stage_sha256": digest(laws), "count": len(output), "rows": output,
            "complement_pair_count": len(complement_pairs), "complement_pairs": complement_pairs,
            "rows_sha256": digest(output), "solver_result_after_blocking": "UNSAT"}


def calibrate():
    raw = FIXTURE.read_bytes()
    require(sha256(raw).hexdigest() == FIXTURE_SHA256, "The predecessor fixture digest changed")
    archive = json.loads(raw)
    start = archive["base"] + archive["births"]
    require((archive["seed"], archive["terminal_birth"], archive["holder"]) == (FIXTURE_SEED, 198, 30)
            and digest(start) == archive["stage_sha256"], "The predecessor fixture identity changed")
    t0 = perf_counter()
    archived = Reader(start, 198)
    try:
        require(archived.rows[0]["twin_states_hex"] and not archived.rows[0]["determined"],
                "The archived stage no longer supplies opposition")
        t1 = perf_counter()
        remaining = residual(start)
        require(remaining["count"] == 120 and remaining["complement_pair_count"] == 60,
                "The archived residual population differs")
        t2 = perf_counter()
    finally:
        archived.close()

    base = [(x, x + 1, x + 2) for x in range(0, ORIGINAL_COUNT, 3)]
    first = [(0, 1, 27), (0, 2, 27)]
    toy = Reader(base + first, 2, holder=27)
    try:
        require(not toy.rows[0]["determined"], "The synthetic initial stage must be open")
        determination = toy.append(3, (1, 2, 27))
        require(determination["determined"] and replay_proof(base + first + [(1, 2, 27)],
                                                            determination["unsat_proof"], holder=27),
                "The synthetic first determination proof did not replay")
        later = toy.append(4, (0, 1, 28))
        require(later["determined"] and later["width"] == 29 and later["unsat_proof"] is None,
                "The synthetic extension does not preserve the first proof boundary")
    finally:
        toy.close()
    return {"archive_birth": 198, "archive_width": archived.rows[0]["width"], "archive_opposition": True,
            "archive_residual_words": remaining["count"], "archive_complement_pairs": remaining["complement_pair_count"],
            "synthetic_first_determination": determination["birth"],
            "synthetic_rup_additions": len(determination["unsat_proof"]["additions"]),
            "seconds": {"archive_first_mark": round(t1 - t0, 6), "archive_residual": round(t2 - t1, 6),
                        "synthetic": round(perf_counter() - t2, 6)}}


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
