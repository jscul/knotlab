"""Closed rows of unrestricted unit transfers, a control using neither growth nor a finite roster."""
import json
from math import comb, log
from pathlib import Path
from statistics import mean
from time import perf_counter

HERE = Path(__file__).resolve().parent


def closed_counts(m, last):
    # Match the two multisets of chosen entries. When the last entry appears
    # j times in each list, its locations in the lists may be chosen independently.
    matches = [1] * (last + 1)
    for _ in range(1, m):
        matches = [sum(comb(k, j)**2 * matches[k-j] for j in range(k+1))
                   for k in range(last+1)]
    # Inclusion-exclusion removes the m stationary choices at each step.
    return [sum(comb(k,j)*(-m)**(k-j)*matches[j] for j in range(k+1))
            for k in range(last+1)]


def compare(data, m, cap=None):
    upper = data["k window"][1]
    last = min(upper,cap) if cap else upper
    counts = closed_counts(m,last)
    ks = range(4,last+1,2)
    x = [log(k) for k in ks]
    degree = m*(m-1)
    y = [log(counts[k]/degree**k) for k in ks]
    mx,my = mean(x),mean(y)
    fitted = -2*sum((u-mx)*(v-my) for u,v in zip(x,y))/sum((u-mx)**2 for u in x)
    observed = data["sources"]["balanced"]["D_return, step-by-step"]
    assert counts[:4] == [1, 0, degree, 2*m*(m-1)*(m-2)]
    return {"m":m, "even k": [ks[0],ks[-1]],"observations":len(ks),
            "unrestricted return fit": fitted, "reported fit":observed,
            "absolute difference":abs(fitted-observed),
            "unrestricted closed count at last even k":counts[ks[-1]]}


def main():
    rows = json.loads((HERE.parent / "b.json").read_text())
    first = json.loads((HERE.parent / "b_round32.json").read_text())
    t = perf_counter()
    compare(rows[0],3,cap=8)
    pilot = perf_counter()-t
    t=perf_counter()
    findings = [compare(rows[0],3),compare(rows[1],4),compare(first[1],4)]
    out={"method":"Count balanced lists of unit transfers by inclusion-exclusion, divide by [m(m-1)]^k, and fit the even window.",
         "same configuration pilot seconds":pilot, "recount seconds":perf_counter()-t,
         "three chains round 66, four chains round 41, four chains round 32":findings}
    (HERE/"unrestricted_returns.json").write_text(json.dumps(out,indent=2)+"\n")


if __name__ == "__main__":
    main()
