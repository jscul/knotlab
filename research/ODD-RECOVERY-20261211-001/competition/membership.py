"""Decide whether rational period-73 pair costs select exactly the strict words.

Input is JSON with a list of 73 positive rational costs (integer or string)
for each of the six oriented steps 1, 27, 2, 54, 4, 108. Entry x pays for
equal letters at x and x+step modulo 73. The optional 'bias' list pays for 1.
"""

import json
import sys
from fractions import Fraction
from pathlib import Path

P = 73
STEPS = (1, 27, 2, 54)
COST_STEPS = (*STEPS, 4, 108)


def rational(value):
    if type(value) not in (int, str):
        raise ValueError("Use an integer or a rational string for each cost and bias")
    return Fraction(value)


def defect(word, x, s):
    return word[x] == word[(x+s) % P] == word[(x+2*s) % P]


def difference(word):
    return sum(
        int(word[x] == word[(x+1) % P]) - int(word[x] == word[(x+27) % P])
        for x in range(P)
    )


def decide(raw):
    cost = {s: [rational(x) for x in raw[str(s)]] for s in COST_STEPS}
    if any(len(v) != P or min(v) <= 0 for v in cost.values()):
        raise ValueError("Expected 73 positive costs for each step")
    if "bias" in raw:
        bias = [rational(x) for x in raw["bias"]]
        if len(bias) != P:
            raise ValueError("Expected 73 site biases")
        if any(bias):
            return {"exact": False, "reason": "site biases split complementary strict words"}

    coefficient = {}
    residuals = []
    for d in (1, 27):
        high = cost[4*d]
        low = [cost[2*d][x] - high[x] - high[(x-2*d) % P] for x in range(P)]
        coefficient[d], coefficient[2*d] = low, high
        residuals.append([cost[d][x] - low[x] - low[(x-d) % P] for x in range(P)])
    gamma = residuals[0][0]
    if any(a != gamma for a in residuals[0]) or any(b != -gamma for b in residuals[1]):
        return {"exact": False, "reason": "strict costs differ"}
    record = json.loads(Path(__file__).with_name("certificate.json").read_text())
    single = record["periods"][1]["single_violated_triple_at_zero"]
    for s in STEPS:
        for key, w in single[str(s)]["one_word_per_difference"].items():
            for x, value in enumerate(coefficient[s]):
                if 2*value + gamma*int(key) <= 0:
                    return {
                        "exact": False, "reason": "one violating triple suffices",
                        "word": w[-x:] + w[:-x],
                    }
    if not gamma:
        return {"exact": True, "reason": "every triple coefficient is positive"}

    ordered = sorted(c for group in coefficient.values() for c in group)
    partial = Fraction()
    possible_counts = []
    for k, c in enumerate(ordered, 1):
        partial += c
        upper = min(72, Fraction(P, 4) + k)
        if k >= 2 and 2*partial <= abs(gamma)*upper:
            possible_counts.append(k)
    if not possible_counts:
        return {"exact": True, "reason": "all multiple violations have a positive margin"}

    # Use small independently checked counterexamples before the general solver.
    for control in record["controls_at_73"].values():
        w = control["word"]
        total = sum(coefficient[s][x] for s in STEPS for x in range(P) if defect(w,x,s))
        if 2*total + gamma*difference(w) <= 0:
            return {"exact": False, "reason": "multiple violating triples", "word": w}
    return solve_remaining(coefficient, gamma, possible_counts)


def solve_remaining(coefficient, gamma, counts):
    from z3 import AtLeast, AtMost, Bool, If, Not, RealVal, Solver, Sum, is_true, sat, unsat

    bits = [Bool(f"b{x}") for x in range(P)]
    markers = []
    penalties = []
    solver = Solver()
    solver.add(Not(bits[0]))
    for s in STEPS:
        for x, value in enumerate(coefficient[s]):
            a, b, c = bits[x], bits[(x+s) % P], bits[(x+2*s) % P]
            flag = (a == b) & (b == c)
            markers.append(flag)
            penalties.append(If(flag, RealVal(str(2*value)), 0))
    skew = Sum([
        If(bits[x] == bits[(x+1) % P], 1, 0) - If(bits[x] == bits[(x+27) % P], 1, 0)
        for x in range(P)
    ])
    solver.add(AtLeast(*markers, min(counts)), AtMost(*markers, max(counts)))
    solver.add(Sum(penalties) + RealVal(str(gamma))*skew <= 0)
    status = solver.check()
    if status == unsat:
        return {"exact": True, "reason": "no remaining violating word meets the cost bound"}
    if status != sat:
        raise RuntimeError(f"Solver returned {status}")
    model = solver.model()
    word = "".join("1" if is_true(model.eval(b, model_completion=True)) else "0" for b in bits)
    marked = [(x,s) for s in STEPS for x in range(P) if defect(word,x,s)]
    assert marked and 2*sum(coefficient[s][x] for x,s in marked) + gamma*difference(word) <= 0
    return {"exact": False, "reason": "multiple violating triples", "word": word}


if __name__ == "__main__":
    print(json.dumps(decide(json.load(sys.stdin)), sort_keys=True))
