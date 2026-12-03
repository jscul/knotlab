"""held.py: readings held as distinctions beside the strict tower.  HELD-READING-20261203-001.

Words are the glossary's; a law is a knot read under not-all-equal (NAE).

The tower P6^h (also S6^h) is read by block majorities layer by layer (TOWER-AMONG-20261203-001, `among.py`): layer 0
is the distinctions, layer l + 1 the majorities of consecutive triples of layer l, up to one reading per group.

**Holding a reading.**  For a block {x, y, z} and a new distinction o, the three knots (x, y, o), (x, z, o), (y, z, o)
hold exactly when o is the opposite of maj(x, y, z) (any two of x, y, z agree, and o must differ from them): the
majority gadget.  A reading of layer l + 1 is held by the gadget on the three held readings of layer l beneath it, so a
held distinction carries a sign: o = (−1)^s · reading, flipping at each layer.  Conversely, under the registered gate a
stage that holds any distinction equal to ±maj of a block holds the gadget: if o = −maj, the triple (x, y, o) misses
exactly 000 and 111, an implied NAE relation the gate refuses unless it is a knot; if o = +maj it misses 001 and 110, a
bond of another shape, always refused.

The gate is the registered one, read by TAKE-UP's exact reader (`among.faithful`); `signed` reads the other gate of the
scaffold swap: a stage is kept when it has an allowed state, no frozen distinction and no tied pair, every implied
three-place relation (of either shape) being laid as a knot (the advisor's direction 2 of TOWER-AMONG, here only as a
swap of the gate rule).
"""
import sys, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TOWER-AMONG-20261203-001'))
import among as am
import takeup as tk

S6 = [(0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)]
PAT = {'P6': am.P6, 'S6': S6}


def gadget(x, y, z, o):
    return [tuple(sorted((x, y, o))), tuple(sorted((x, z, o))), tuple(sorted((y, z, o)))]


def blocks(n, layer):
    """the blocks of a layer: layer-l reading i (0-based) is the majority of distinctions i*3^l .. (i+1)*3^l - 1"""
    size = 3 ** layer
    return [list(range(i * size, (i + 1) * size)) for i in range(n // size)]


def group_of(i, n_readings):
    return 3 * i // n_readings


class Holder:
    """holds readings of the tower's layers by gadgets, allocating new distinctions from `nxt`"""

    def __init__(self, n, nxt):
        self.n = n; self.nxt = nxt
        self.held = {}          # (layer, index) -> (distinction, sign): distinction = sign * reading (sign +1 or -1)
        for i in range(n):
            self.held[(0, i)] = (i, 1)
        self.knots = []

    def hold(self, layer, i):
        """hold reading i of `layer` (holding what lies beneath first); returns the knots added"""
        if (layer, i) in self.held:
            return []
        added = []
        for j in range(3 * i, 3 * i + 3):
            added += self.hold(layer - 1, j)
        (x, sx), (y, sy), (z, sz) = (self.held[(layer - 1, j)] for j in range(3 * i, 3 * i + 3))
        assert sx == sy == sz
        o = self.nxt; self.nxt += 1
        g = gadget(x, y, z, o)
        self.held[(layer, i)] = (o, -sx)
        self.knots += g; added += g
        return added


def signed_gate(knots):
    """the swapped gate: allowed state, no frozen distinction, no tie; implied relations of either shape are laid"""
    V, T = am.compact(knots)
    r = tk.Reader(V, T).read()
    return bool(r['allowed']) and not r['frozen'] and not r['ties']


def prefixes_pass(base, births, gate=am.faithful):
    """the gate on every prefix base + births[:i]; returns the index of the first refusal or None"""
    for i in range(1, len(births) + 1):
        if not gate(base + births[:i]):
            return i
    return None
