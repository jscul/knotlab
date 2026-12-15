# Named check with one and two prepared fourteens

The boundary for this check is one fixed order of the old five's two singles and the two \(C\) doubles, zero or one seven-service expansion, and two precursory doubles per final leaf, followed by \(g\), the three \(W\) doubles and a cross in each leaf in order. Compare just the two changes on which the proof relies. First time the case without an expansion, under a 512 MiB address-space cap and 20 seconds. Use the same cap for the one-expansion check. These are tests of the physical tables and whole paying sizes; the general result uses the [product proof](causal-stock.md).

From the repository root run the Python block with argument 1 or 2. It loads the earlier symbolic missing-word checker and the separate physical update. It writes no results to the checkout.

~~~python
from importlib import import_module
from pathlib import Path
import sys

sys.path.insert(0, str(Path("research/PRICE-A-CHANGE-20261215-001/replay").resolve()))
work = import_module("return")
from endpoints import Tape, actual, check_j_pretype, word_pay, word_permission
from restart import law

law.LIMIT = 15
k = int(sys.argv[1])
assert k in (1, 2)
t = Tape()
f = t.source
for i in range(2):
    t.append((t.b[1+i], t.c[i]), "single")
p = t.append(t.c[2:4], "P")
q = t.append(t.c[4:6], "Q")
leaves = [q]
if k == 2:
    left = t.append(q[:2], "left")
    right = t.append(q[2:4], "right")
    private = t.append(q[4:], "filter")
    i = t.append(private[:2], "filter first double")
    h = t.append(private[2:4], "filter second double")
    t.append((i[0], h[0]), "filter cross")
    t.append((private[4], i[1]), "filter last")
    leaves = [left, right]
groups = []
for leaf in leaves:
    i = t.append(leaf[:2], "arm I")
    h = t.append(leaf[2:4], "arm H")
    groups.append((leaf[4:], i, h))
w = t.append((t.b[3], p[0]), "g")
g = len(t.rows)
for j in (0, 2, 4):
    t.append(w[j:j+2], "spend W")
targets = []
for centre, i, h in groups:
    t.append((i[0], h[0]), "J")
    targets.append((len(t.rows), (centre[0], i[1])))
diagram, words, parts = actual(t)
s = [16, 20, 24, 28]
if k == 2:
    s += list(range(32, 57, 4))
s += [26 + 6*k + 4*j for j in range(2*k)]
s += [26 + 14*k]
assert [r["acting_part"] for r in t.rows[f:g]] == s
out = [len(p.names) for p in parts[g]]
assert out.count(14) == k and 28 in out
for (j, watch), group in zip(targets, groups):
    check_j_pretype(diagram, words[j-1], group)
    assert word_permission(diagram, words[j-1], watch) == "offered"
    assert word_permission(diagram, words[j], watch) == "refused"

def replay(start, rival):
    truth = words[start-1]
    checks = {}
    watches = {f: (t.t[0],t.b[4]), g: (t.b[4],t.a[1]), **dict(targets)}
    for row in t.rows[start-1:]:
        rank = row["rank"]
        pair = rival if rank == start else row["pair"]
        assert word_permission(diagram, truth, pair) == "offered"
        before = word_permission(diagram, truth, watches[rank]) if rank in watches else None
        truth = word_pay(diagram, truth, row, pair)
        if rank in watches:
            checks[rank] = (before, word_permission(diagram, truth, watches[rank]))
    return truth, checks

changed_f, observations_f = replay(f, (t.a[0], t.a[5]))
changed_g, observations_g = replay(g, (p[0], p[5]))
saved = ("offered", "offered")
assert observations_f[f] == observations_f[g] == observations_g[g] == saved
for rank, watch in targets:
    assert observations_f[rank] == ("offered", "refused")
    assert observations_g[rank] == saved
    assert word_permission(diagram, changed_g, watch) == "offered"
if k == 2:
    for a,b in ((0,1),(1,0)):
        first = targets[a][1]
        next_row = {"pair": first, "issue": law.six(len(t.rows)+1)}
        after = word_pay(diagram, changed_g, next_row, first)
        assert word_permission(diagram, after, targets[b][1]) == "refused"
print(k, s, sorted(out), observations_f, observations_g)
~~~

The one-leaf pilot passed in 0.13 seconds using 22,892 KiB. At fixed two leaves the bounded check passed in 0.42 seconds using 52,176 KiB. The initial \(f\) was seed birth 9. The two-leaf \(g\) was birth 25, paid in 54 names; its actual descendants had sizes \(28,14,14,2\). Other seed families of sizes \(24,22,2,2\) lay outside that part. At \(f'\) the watches at 9 and 25 were both restored, but the watches at 29 and 30 were both lost. At \(g'\) the watches at 25, 29 and 30 were restored, the last two each separately even after both actual target payments. Actually paying one restored watch made the other unavailable in both orders. The one-leaf result had the same individual outcomes at births 9, 16 and 20. This check uses the native pair reduction for the observed part sizes and the literal missing-word update for the changed tapes. The algebra supplies the arbitrary-\(k\) claim and the all-rival conclusion for the initial \(f\).
