"""Look for an unavailable required mixed word using only names earlier than 92."""

from itertools import combinations
from math import comb
import random

from pysat.solvers import Glucose4

from job import clauses, previous


def model(solver):
    return sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)


def earlier_mixed(stage_before, offer, width):
    fixed = previous.OLDER
    stored = []
    columns = [0] * len(fixed)
    full = 0
    queries = 0
    examined = 0
    rng = random.Random(910206)
    with Glucose4(bootstrap_with=clauses((*stage_before, offer))) as solver:
        def remember():
            nonlocal full
            state = model(solver)
            bit = 1 << len(stored)
            full |= bit
            stored.append(state)
            for v in fixed:
                if state & (1 << v):
                    columns[v] |= bit

        for _ in range(128):
            preferences = rng.getrandbits(width)
            solver.set_phases([n + 1 if preferences & (1 << n) else -n - 1 for n in range(width)])
            if not solver.solve():
                raise ValueError("the raw determining endpoint should realize both outputs")
            remember()
        for a, b, c in combinations(fixed, 3):
            for word in (1, 2, 3):
                examined += 1
                # Normalize the first value to zero by global complementation.
                b_diff, c_diff = columns[a] ^ columns[b], columns[a] ^ columns[c]
                bset = b_diff if word & 2 else full ^ b_diff
                cset = c_diff if word & 1 else full ^ c_diff
                if bset & cset:
                    continue
                pins = (-a - 1, b + 1 if word & 2 else -b - 1, c + 1 if word & 1 else -c - 1)
                queries += 1
                if solver.solve(assumptions=pins):
                    remember()
                else:
                    with Glucose4(bootstrap_with=clauses(stage_before)) as prior:
                        if not prior.solve(assumptions=pins):
                            raise AssertionError("the required mixed word was absent before the second offer")
                        counterstate = model(prior)
                    return {"earlier_mixed_word_lost": True, "triple": (a, b, c),
                            "word": format(word, "03b"), "prior_state_hex": hex(counterstate),
                            "mixed_classes_examined": examined, "missing_class_sat_queries": queries}
    if examined != 3 * comb(len(fixed), 3):
        raise AssertionError("earlier projection census incomplete")
    return {"earlier_mixed_word_lost": False, "mixed_classes_examined": examined, "missing_class_sat_queries": queries,
            "all_required_earlier_mixed_words_covered_up_to_complement_by": [hex(s) for s in stored]}
