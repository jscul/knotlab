"""Reprice the two target widths in both passes of the passage check."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "passage"))
import size as s


def run(price, width, depth=12):
    assert 0 <= price <= s.SCALE and width >= 14 and width % 2 == 0
    assert not s.intermediate and s.ceiling == s.SCALE  # one fresh process per run
    old = s.reward

    def reward(c, receipt, rest):
        return price if c == 10 else old(c, receipt, rest)

    s.reward = reward
    s.admit([8, *range(14, width + 1, 2)], depth)
    print("maximum intermediate", s.ceiling)
    for n, fee in ((10, price), (12, s.SCALE)):
        cost, split = s.source(n, depth)
        print("source", n, "fee", fee, "bound", cost, "split", split)


if __name__ == "__main__":
    run(*map(int, sys.argv[1:]))
