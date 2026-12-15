"""Exact cross-checks of the mixed opening and bounds on later starts."""
from fractions import Fraction as F
from math import prod
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def residual():
    """Subprobabilities. Include both immediate third-loss types."""
    from census import third, pairs, move, L, which
    mass = [F(0) for _ in range(7)]

    def consume(parts, p, time):
        if time == 6:
            mass[len(set(which(parts)) & set(L.six(4)))] += p
        else:
            for paid, cost in pairs(parts):
                consume(move(parts, paid, time+1), p*cost, time+1)
    for side, m in [('U', 15), ('C', 18)]:
        consume(third(side)[0], F(24,45)*F(m,91), 3)
    assert sum(mass) == F(88,455)
    return mass


def upper(horizon, mass, stronger=True):
    values = [F(0)]*7
    for j in range(horizon, 6, -1):
        h = 6+4*(j-1)
        old = values
        values = [old[0]+int(j >= 9)]
        for k in range(1, 7):
            # Probability of a double among the k. All unused members of
            # the same issue remain interchangeable in a common part.
            if stronger:
                ends = F(k*(k-1), h*(h-1)), F(k*(k-1), h*max(1,k-1+k%2))
            else:
                ends = F(0), F(k if k>1 else 0, h)
            def expectation(d):
                b = F(2*k,h)-2*d
                return (1-d-b)*old[k]+b*old[k-1]+d*old[max(k-2,0)]
            values.append(max(map(expectation,ends)))
    return sum(p*v for p,v in zip(mass,values))


def race():
    g = [F(1), F(1,2)]
    for k in range(2, 7):
        g.append(max(F(2*k,2*k+2)*g[-1], F(k,k+2)*g[-2]))
    assert g[-1] == F(1,4)
    inside = (1-F(2,18))*g[6]+F(4,9)*(g[5]-g[6])+F(1,9)*(g[4]-g[6])
    # One of the W-single events also spends this slot when in same part.
    return g, inside-F(12,18*15)*(g[5]-g[6]), inside


def report():
    mass = residual()
    g, a, b = race()
    gate = F(88,455)
    price = F(24,45)*F(18,91)
    def continuation(j, choices):
        return prod(F(2*n,(6+4*t)*(3+4*t)) for t,n in enumerate(choices,j))
    # At this stage the active part has h-2 names.
    n6 = price*continuation(3,[25,16,45])
    n9 = price*continuation(3,[15,6,1,25,16,9])
    assert n6 == F(json.loads((HERE/'horizon-6.json').read_text())[
        'weights']['overall']['both_direct'])
    assert n6 == F(1280,5686681)
    report = dict(gate=gate,six=n6,nine_subset=n9,
                  old_slot=g,inside=a,outside=b,
                  all_12=gate*(10*a+2*b),within_10=gate*10*a,
                  nominations=2*gate*10*a,
                  surviving_after_six=mass)
    for k in (6,9):
        for f in (34,60):
            report[f"cost_{k}_in_{f}"] = (n6 if k==6 else n9)*prod(
                F(6+4*i,f+4*i) for i in range(k))
    for strong in (False,True):
        j = 39
        while upper(j+1,mass,strong) < 1:
            j += 1
        at = upper(j,mass,strong)
        assert at < 1
        report['using_parts' if strong else 'relaxed'] = dict(
            through=j, bound=at, next_bound=upper(j+1,mass,strong))
    return report


if __name__ == '__main__':
    print(json.dumps(report(),indent=2,default=str))
