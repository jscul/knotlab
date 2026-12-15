"""The referee's independent exact engine of KEPT-CHANGES-20261214-001 (referee-R1/law.py), wrapped with the World
interface of engine.py (where, parts, pay). Used as a second engine for every witness."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "KEPT-CHANGES-20261214-001" / "referee-R1"))
from law import State, IllegalMove  # noqa: E402


class _P:
    def __init__(self, names):
        self.names = names


class RefWorld:
    def __init__(self):
        self.s = State.seed(); self._index()

    def _index(self):
        self.parts = {i: _P(sorted(p.names)) for i, p in enumerate(self.s.parts)}
        self.where = {n: i for i, p in self.parts.items() for n in p.names}

    def pay(self, x, y, U):
        try:
            self.s.step(x, y, tuple(U))
        except IllegalMove as e:
            raise AssertionError(str(e))
        self._index()
