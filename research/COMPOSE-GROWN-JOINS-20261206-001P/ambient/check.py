"""Can a prime eight-name word already occur in the complete enrolled lower?"""
from hashlib import sha256
from itertools import combinations
from math import comb, gcd
from pathlib import Path
from time import monotonic
import json

from pysat.solvers import Cadical195, Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = "GROWN-RECURSION-20261205-001J"
FILE = ROOT / "artifacts" / SOURCE / (SOURCE + "-E001_unselected") / "donors/group-0.json"
EXPECTED = "95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b"
WIDTH = 8
LIMIT = 20000


def subset_at(rank):
    names = []
    for i in range(27):
        width = WIDTH - len(names)
        if not width:
            break
        count = comb(26 - i, width - 1)
        if rank < count:
            names.append(i)
        else:
            rank -= count
    return tuple(names)


def assumptions(names, word):
    return [name + 1 if (word >> (WIDTH - 1 - j)) & 1 else -(name + 1)
            for j, name in enumerate(names)]


def read(solver, names):
    full = (1 << WIDTH) - 1
    allowed = set()
    for word in range((full + 1) // 2):
        if solver.solve(assumptions=assumptions(names, word)):
            allowed.update((word, full ^ word))
    return allowed


def format_words(words):
    return [format(w, "08b") for w in sorted(words)]


def run():
    start = monotonic()
    raw = FILE.read_bytes()
    assert sha256(raw).hexdigest() == EXPECTED
    roster = json.loads(raw)["base"]
    triples = [set(row) for row in roster]
    clauses = [[sgn * (v + 1) for v in triple] for triple in roster for sgn in (-1, 1)]
    total = comb(27, WIDTH)
    stride = 66791
    while gcd(stride, total) > 1:
        stride += 1
    masks = [1 << i for i in range(WIDTH)]
    full = set(range(1 << WIDTH))
    screened = 0
    any_prime = None
    proper_table = None
    with Cadical195(bootstrap_with=clauses) as solver:
        for attempt in range(LIMIT):
            rank = (attempt * stride) % total
            names = subset_at(rank)
            if any(triple <= set(names) for triple in triples):
                continue
            screened += 1
            allowed = read(solver, names)
            missing = full - allowed
            prime = {w for w in missing if all((w ^ bit) in allowed for bit in masks)}
            if not prime:
                continue
            row = dict(attempt=attempt + 1, rank=rank, names=names, lost=format_words(missing),
                       prime=format_words(prime), full_proper_projections=missing == prime)
            if any_prime is None:
                any_prime = row
            if missing == prime:
                proper_table = row
                break
    for result in (any_prime, proper_table):
        if result is None:
            continue
        with Glucose4(bootstrap_with=clauses) as other:
            names = result["names"]
            words = [w for w in full if other.solve(assumptions=assumptions(names,w))]
            assert format_words(full - set(words)) == result["lost"]
            result["proper_sizes"] = [len({tuple((w >> k) & 1 for k in range(WIDTH) if k != i)
                                               for w in words}) for i in range(WIDTH)]
    return dict(population=total, stride=stride, limit=LIMIT, visited=attempt+1, graded=screened,
                lower_sha256=EXPECTED, first_prime=any_prime, first_all_proper=proper_table,
                wall_seconds=monotonic()-start)


if __name__ == "__main__":
    (HERE / "result.json").write_text(json.dumps(run(),indent=2)+"\n")
