"""Direction 1's closing reader with one addition: a lower that keeps growing.

`Growing` subclasses the snapshot `closings_snapshot.Census` and changes none of its decisions. It adds
`add_lower(knot)` for the growing reading of a prefix: a later knot wholly on the originals joins the lower, with its
own omission selector, and the original supports are recomputed. Upper supports already derived are not redone,
since the reader derives along births only. Upper knot ids (`kid`) stay distinct because the lower only grows between
births. Credited closings report which of their lower causes are such late knots.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from closings_snapshot import SEL, Census  # noqa: E402


class Growing(Census):
    def __init__(self, base, V, kmax=13, kmax_original=4, cap=12):
        self.kmax_original = kmax_original
        super().__init__(base, V, kmax=kmax, kmax_original=kmax_original, cap=cap)
        self.first_late = len(self.base)
        self.late = 0

    def add_lower(self, knot):
        knot = tuple(sorted(knot))
        assert max(knot) < self.V
        i = len(self.base)
        assert SEL + i < 2 * SEL
        self.base.append(knot)
        a, b, c = knot
        g = SEL + i
        self.solver.add_clause([a + 1, b + 1, c + 1, -g])
        self.solver.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
        self.on.append(g)
        self._hold(knot)
        self.late += 1
        self._original_supports(self.kmax_original)

    def write(self, knot, fresh):
        out = super().write(knot, fresh)
        if out is not None and out['credited']:
            out['late_causes'] = [k for k in out['causes'] if k >= self.first_late]
        return out
