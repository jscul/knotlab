"""Named check of the common prefix and its two commuting exchanges."""
import sys
from itertools import product
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "replay"))
sys.path.insert(0, str(here.parents[1] / "REBUILD-SPLITS-20261213-001/short"))
from check import R, BASE, legal_tape, watch, seed_check
from exchange import equal


def history(bits):
    add = BASE.birth_factory()
    rows = []

    def pay(x, y):
        row = add(f"slot {len(rows)+1}", (x,y))
        rows.append(row)
        return row.output

    q = pay(1,2)
    left = []
    for _ in range(4):
        b = pay(*q[:2])
        left.append(pay(*q[2:4]))
        q = pay(*q[4:6])
        p = pay(*b[:2])
        s = pay(*b[2:4])
        t = pay(*p[:2])
        w = pay(b[4],p[2])
        pay(t[0],w[0])
        pay(s[0],p[3])
    assert [x[0] for x in left] == [21,75,129,183]
    swap = {}
    selected = []
    for bit, plus, minus in zip(bits,(left[0],left[3]),(left[1],left[2]),strict=True):
        if not bit:
            swap.update(zip(plus+minus,minus+plus))
        selected.append(pay(*(plus if bit else minus)[:2]))
    pay(selected[0][0],3)
    assert rows[-1].pair == (231,3)
    assert (selected[1][0],q[0]) == (237,189)
    return rows,swap


def run(pilot):
    seed_check()
    seed = R.POLICY.seed()
    reference, _ = history((1,1))
    base = legal_tape(seed, reference)
    watch(base,10,(20,4),"refused")
    watch(base,37,(182,4),"refused")
    for bits in ([(0,1)] if pilot else product((0,1),repeat=2)):
        tape, swap = history(bits)
        assert tape[:37] == reference[:37]
        actual = legal_tape(seed, tape)
        for at in range(37,41):
            assert equal(base[at], actual[at], swap)
            if at < 40:
                assert tuple(swap.get(n,n) for n in reference[at].pair) == tape[at].pair
                assert reference[at].output == tape[at].output
        watch(actual,40,(237,189),"refused")
        for b, at in zip(bits, (10,37), strict=True):
            row = tape[at-1]
            omitted = legal_tape(seed,tape,(row.role,))
            BASE.row_correspondence(actual[-1],omitted[-1],(row,))
            watch(omitted,40,(237,189),"written" if b else "refused")
        print(bits, tape[37].pair, tape[38].pair, "checked")

if __name__ == "__main__":
    run("--pilot" in sys.argv)
