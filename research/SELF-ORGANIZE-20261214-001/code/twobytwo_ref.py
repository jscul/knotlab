"""Test 2 rerun on an independent engine: the referee's exact law of KEPT-CHANGES-20261214-001.

That engine (referee-R1/law.py, a tree of parity tables) was written separately from law3.py and
validated by its author against physical assignments. Here it replaces World in twobytwo.py;
everything else (draws, matching, classes) is unchanged.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "KEPT-CHANGES-20261214-001" / "referee-R1"))
from law import State, IllegalMove  # noqa: E402
import twobytwo  # noqa: E402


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


if __name__ == "__main__":
    twobytwo.World = RefWorld
    seed, trials, prefix, follow = map(int, sys.argv[1:5])
    res = twobytwo.run(seed, trials, prefix, follow)
    res["engine"] = "referee law.py (KEPT-CHANGES-20261214-001)"
    out = Path(__file__).resolve().parent.parent / "results" / \
        f"twobytwo_ref_{twobytwo.VARIANT}_{twobytwo.FOLLOW}_{twobytwo.CLASSES}_{seed}_{trials}_{prefix}.json"
    json.dump(res, open(out, "w"))
    print(json.dumps(res)[:1500])
