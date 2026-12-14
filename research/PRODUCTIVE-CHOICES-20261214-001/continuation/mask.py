"""Raw physical omission and matching checks for one earlier paid parity and a later question."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "replay"))
import check as direct


def inspect(history, options):
    state = direct.RAW.MissingQuery(history)
    return tuple(int(state.offered(b.pair)) for b in options)


def example(x, z):
    k = len(z)
    assert len(x) == 2*k and k >= 2
    new = direct.Numbering()
    rows = []

    def fresh(a, b):
        row = new.row("pay", a, b)
        rows.append(row)
        return row.output

    six = [tuple(range(3, 9)), fresh(1, 2)]
    triples = []
    for _ in range(6*k-2):
        a, b, *six = six
        triples.extend((a[3:], b[3:]))
        six.extend(fresh(a[i], b[i]) for i in range(3))

    def leaf(i, bit):
        pair = six[2*i:2*i+2]
        fresh(triples[i][bit], pair[bit][0])
        return pair, bit

    def merge(a, b, conjunction=False):
        # Give every birth role an input-independent block of names.
        p, u = a
        q, v = b
        plan = direct.plan("merge", new.next_name, (p, q))
        new.next_name += 300
        rows.extend(plan.lower)
        start = len(rows)
        rows.append(plan.meetings[2*u+v])
        for seq in plan.decoders:
            rows.extend(seq)
        out = u & v if conjunction else u ^ v
        K = plan.decoders[2*u+1-v][-1].output
        fresh(K[0], plan.receiving[out][0])
        rows.extend(plan.last_conversion)
        rows.append(plan.reports[out])
        return (plan.rails, out), plan, start

    def combine(xs):
        while len(xs) > 1:
            a, b, *rest = xs
            xs = rest + [merge(a, b)[0]]
        return xs[0]

    leaves = [leaf(i, bit) for i, bit in enumerate(x)]
    first, second = [], []
    for i in range(k):
        (p, t), plan, _ = merge(*leaves[2*i:2*i+2])
        a = [row.output for row in plan.lower[4:6]]
        c = [fresh(p[1][j], p[0][j]) for j in (1, 2)]
        d = [fresh(*p[1-v][4:6]) for v in range(2)]
        fresh(d[t][0], a[t][0])
        fresh(d[t][1], c[t][0])
        first.append((a, t))
        second.append((c, t))
    parity = combine(first)
    cut = len(rows)
    assert cut == 88*k-36
    later = [leaf(2*k+i, bit) for i, bit in enumerate(z)]
    answers = [merge(c, j, True)[0] for c, j in zip(second, later)]
    other = combine(answers)
    (_, result), last, step = merge(other, parity)
    assert len(rows) == 151*k-36
    assert result == sum((x[2*i]^x[2*i+1])*(1-z[i]) for i in range(k)) % 2
    # A later legal payment certifies the full preceding prefix through
    # nonemptiness of the missing set on backwards lifting.
    valid = inspect(rows[:-1], last.reports)
    assert valid == (1-result, result)
    live = inspect(rows[:step], last.meetings)
    assert live == tuple(int((a, b) == (other[1], parity[1])) for a, b in direct.BITS)
    held = rows[:cut-1]+rows[cut:step]
    both = inspect(held, last.meetings)
    assert both == tuple(int(a == other[1]) for a, b in direct.BITS)
    exposed = [birth for birth, answer in zip(last.meetings, both) if answer]
    for a,b in (exposed, exposed[::-1]):
        assert inspect(held+[a], [b]) == (1,)
    return dict(x=x, z=z, t=[p[1] for p in first], cut=cut, paid=rows[cut-1].pair, b=parity[1],
                actual=live, withheld=both, proposals=[b.pair for b in last.reports],
                result=result, payments=len(rows))


if __name__ == "__main__":
    sys.setrecursionlimit(12000)
    cases = [("0101","00")]
    if "--pilot" not in sys.argv:
        for i in range(6):
            bits = "".join(str(int(c) ^ int(j == i)) for j,c in enumerate("010100"))
            cases.append((bits[:4], bits[4:]))
        cases.extend([("0000","10"), ("010100","100"), ("000000","100")])
    outcomes = [example(tuple(map(int, x)), tuple(map(int, z))) for x,z in cases]
    if "--pilot" not in sys.argv:
        assert all(t["result"] != outcomes[0]["result"] for t in outcomes[1:7])
        for group in (outcomes[:8], outcomes[8:]):
            assert all(t["proposals"] == group[0]["proposals"] for t in group)
        for a, b in ((outcomes[5], outcomes[7]), (outcomes[8], outcomes[9])):
            assert a["paid"] == b["paid"] and a["z"] == b["z"] and a["result"] != b["result"]
            assert a["b"] == b["b"] == 0 and a["t"] != b["t"]
    print(json.dumps(outcomes, indent=1))
