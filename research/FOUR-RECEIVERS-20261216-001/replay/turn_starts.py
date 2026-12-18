"""The supplied starts of turn_theorem.py have full one-letter erasures:
every start with k = 2 sixes and an exterior of two names (all 742 valid
assignments), every k = 2 and k = 3 start without an exterior, checked on
the literal table; and the invalid assignments (two members of one Sigma(x)
one issue apart, or adjacent settings sharing a list) fail the check.
"""
import itertools
import json
import random
import sys
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import turn_lib as T  # noqa: E402
import turn_theorem as TH  # noqa: E402

HERE = __file__.rsplit("/", 1)[0]


def start_table(k, ext, Sigma):
    names = list(range(1, 6 * k + 1 + ext))

    def pred(bits):
        ok = np.ones(bits.shape[0], dtype=bool)
        sig = []
        for i in range(k):
            s = bits[:, 6 * i:6 * i + 6].sum(axis=1)
            ok &= (s > 0) & (s < 6)
            sig.append(s % 2)
        good = np.zeros(bits.shape[0], dtype=bool)
        for x, S in Sigma.items():
            mx = np.ones(bits.shape[0], dtype=bool)
            for j, v in enumerate(x):
                mx &= bits[:, 6 * k + j] == v
            for sg in S:
                m = mx.copy()
                for i in range(k):
                    m &= sig[i] == sg[i]
                good |= m
        return ok & good
    return T.Lit.from_predicate(names, pred)


def main():
    out = {}
    sets2 = TH.independent_sets(2)
    ass = TH.valid_exterior_assignments(2, sets2, random.Random(1))
    out["k2 exterior valid starts"] = len(ass)
    out["k2 exterior valid starts with erasures"] = sum(start_table(2, 2, A).erasures_ok() for A in ass)
    out["k2 no exterior"] = [start_table(2, 0, {(): set(S)}).erasures_ok() for S in sets2].count(True)
    sets3 = TH.independent_sets(3)
    out["k3 no exterior"] = [start_table(3, 0, {(): set(S)}).erasures_ok() for S in sets3].count(True)
    out["k3 sets"] = len(sets3)
    # invalid ones fail
    bad = [{(): {(0, 0), (1, 0)}}, {(0, 0): {(0, 0)}, (0, 1): {(0, 0)}}]
    out["invalid starts fail"] = [not start_table(2, 2 if len(next(iter(A))) else 0, A).erasures_ok() for A in bad]
    json.dump(out, open(HERE + "/turn_starts.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
