"""Exact physical replays with work on the first line after it pays into the comparison."""
import importlib.util
import itertools
import json
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / "COMBINE-CHOICES-20261212-001/rhythms/check.py"
SPEC = importlib.util.spec_from_file_location("earlier_returns", SOURCE)
law = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(law)


def pay(s, *rows):
    return law.write(s, rows)


def match(order, choices):
    names, opening, forks, carriers, donor, c, d = law.opening()
    first = [forks[i][choices[i]] for i in (0, 1)]
    for f in forks:
        assert all(law.verdict(opening, [a]) for a in f)
        assert not law.verdict(opening, f)
    prefix = pay(opening, *first)
    assert pay(opening, *reversed(first)).live == prefix.live
    receipts = []
    paid = []
    submitted = {}
    current = list(choices)
    carriers = list(carriers)
    u = None
    tape = prefix
    for event in order:
        i = int(event.lower() == "b")
        prep, options, carriers[i], signals, mid = law.line_plan(
            names, *carriers[i], donor if i else None)
        if i:
            donor = mid.output[1]
        current[i] ^= 1
        tape = pay(tape, *prep)
        law.fits(tape, options, {current[i]})
        tape = pay(tape, options[current[i]])
        paid.extend([*prep, options[current[i]]])
        if event.isupper():
            if i:
                u = mid.output
            assert i not in submitted
            submitted[i] = current[i]
            deposits = [names.birth("submit", signals[a][1], target[i])
                        for a, target in enumerate((c, d))]
            law.fits(tape, deposits, {current[i]})
            b = deposits[current[i]]
            receipts.append((len(paid), i))
            tape = pay(tape, b)
            paid.append(b)
    assert len(submitted) == 2
    f = names.birth("common F", c[2], d[2])
    t = names.birth("common T", u[4], d[3])
    w = names.birth("common W", c[4], c[5])
    v = names.birth("common V", d[4], d[5])
    offers = [names.birth("report P", w.output[0], f.output[0]),
              names.birth("report Q", v.output[0], t.output[0])]
    actual = int(all(x == 0 for x in submitted.values()))
    answers = []
    for omissions in ([], receipts[:1], receipts[1:], receipts):
        dropped = {k for k, _ in omissions}
        test = tape if not omissions else pay(prefix, *(r for k, r in enumerate(paid) if k not in dropped))
        test = pay(test, f, t, w, v)
        results = [law.verdict(test, [r]) for r in offers]
        joint = law.verdict(test, offers)
        keep = [submitted[i]
                for k, i in receipts if k not in dropped]
        assert results == [keep.count(0) < 2, keep.count(1) == 0]
        assert joint == all(results)
        if joint:
            for pair in (offers, offers[::-1]):
                pay(test, *pair)
        answers.append([*results, joint])
        if not omissions:
            post = pay(test, offers[actual])
            prep, next_pair, *_ = law.line_plan(names, f.output, t.output)
            later = pay(post, *prep)
            law.fits(later, next_pair, {1-actual})
            pay(later, next_pair[1-actual])
            withheld = pay(test, *prep)
            law.fits(withheld, next_pair, {0, 1})
            for pair in (next_pair, next_pair[::-1]):
                pay(withheld, *pair)
    return dict(order=order, choices=choices, submissions=[submitted[i] for i in range(2)],
                deposits=[k+15 for k, _ in receipts], comparison=len(paid)+19,
                named=[r.pair for r in offers], winner=actual, later=[r.pair for r in next_pair],
                next_winner=1-actual, omit_in_order=answers)


if __name__ == "__main__":
    checks = []
    for order in ("AaBb","BbAa","aBbbAb"):
        run = [match(order, t) for t in itertools.product((0, 1), repeat=2)
               if "--pilot" not in sys.argv or t == (1, 1)]
        assert all((r["named"], r["later"]) == (run[0]["named"], run[0]["later"]) for r in run)
        checks.extend(run)
        if "--pilot" in sys.argv:
            break
    print(json.dumps(checks, indent=1))
