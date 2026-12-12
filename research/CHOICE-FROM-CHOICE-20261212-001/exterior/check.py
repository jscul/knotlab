"""Directly quantify the spent names at one fixed setting of every untested letter."""
import argparse
from itertools import combinations, product
import json
from pathlib import Path

from pysat.solvers import Solver


PRIMITIVE = json.loads(Path(__file__).resolve().parents[1].joinpath("primitive.json").read_text())
ALLOWED = set(PRIMITIVE["allowed"])
ALL = range(64)
MASKS = (48, 12, 3)
EXTERIORS = ((14, 20, 26, 32, 37, 38), (20, 25, 26, 31, 32, 37, 38))


class Record:
    """Construct the physical rows independently, with the first choice withheld."""
    def __init__(self, preparation, entrance):
        self.rows = [tuple(range(1, 9))]
        self.live = set(self.rows[0])
        self.bits = {}
        self.birth(1, 2)
        self.birth(3, 9)
        for pair in (((4, 10), (5, 11)), ((4, 5), (10, 11)))[preparation]:
            self.birth(*pair)
        self.birth(6, 15)
        self.q = self.birth(7, 8)
        assert self.q == tuple(range(39, 45))
        other = self.live - set(self.q)
        assert set(EXTERIORS[entrance]) <= other
        self.bits.update({n: int(n in EXTERIORS[entrance]) for n in other})

    def birth(self, i, j):
        assert i != j and {i,j} <= self.live and not ({i,j} & self.bits.keys())
        start = 9 + 6 * (len(self.rows) - 1)
        new = tuple(range(start, start+6))
        self.rows.append((i,j,*new))
        self.live.difference_update((i,j))
        self.live.update(new)
        return new

    def fix(self, names, word):
        assert set(names) <= self.live and not (set(names) & self.bits.keys())
        self.bits.update(zip(names,map(int,word),strict=True))

    def prepare(self, q):
        a = self.birth(*q[:2])
        b = self.birth(*q[2:4])
        c = self.birth(*a[:2])
        d = self.birth(*q[4:])
        e = self.birth(*a[2:4])
        self.fix(a[4:], "10")
        self.fix(c, "110000")
        self.fix(e, "100000")
        outputs = []
        for k in (b,d):
            p = self.birth(*k[:2])
            s = self.birth(*k[2:4])
            t = self.birth(*p[:2])
            w = self.birth(k[4],p[2])
            self.fix(k[5:], "0")
            self.fix(p[3:], "110")
            self.fix(w, "110000")
            outputs.append((s,t))
        return outputs

    def offer(self, s, t):
        self.fix(s[1:], "11000")
        self.fix(t[1:], "11000")
        return s[0],t[0]

    def delayed(self, branch):
        left = self.prepare(self.q)
        x = self.offer(*left[branch])
        s,t = left[1-branch]
        self.fix(t,"110000")
        right = self.prepare(s)
        y,z = [self.offer(*g) for g in right]
        assert self.live - self.bits.keys() == set(x+y+z)
        assert len(self.rows) == 33 and len(self.bits) == 130
        return x,y,z

    def missing(self, inputs):
        # Forbid every row outside the K1-K3 checked primitive. The solver may
        # choose all 66 spent names anew for each of the 64 candidate words.
        blocked = [f"{i:08b}" for i in range(256) if f"{i:08b}" not in ALLOWED]
        assert len(blocked) == 126
        with Solver(name="g4") as solver:
            for row in self.rows:
                for word in blocked:
                    solver.add_clause([n if bit=="0" else -n for n,bit in zip(row,word,strict=True)])
            for n,bit in self.bits.items():
                solver.add_clause([n if bit else -n])
            result = set()
            for i in ALL:
                pins = [n if bit=="1" else -n for n,bit in zip(inputs,f"{i:06b}",strict=True)]
                if not solver.solve(assumptions=pins):
                    result.add(i)
                else:
                    ones = {v for v in solver.get_model() if v > 0}
                    assert all("".join(str(int(n in ones)) for n in row) in ALLOWED for row in self.rows)
                    assert all((n in ones) == bool(bit) for n,bit in self.bits.items())
                    assert all((abs(n) in ones) == (n>0) for n in pins)
            return result


def expected(entrance):
    return {int("".join(blocks),2) for blocks in product(("00","01","10"), repeat=3)
            if sum(w != "00" for w in blocks) % 2 == entrance}


def read_masks(words):
    results = {}
    for size in range(1,4):
        for indices in combinations(range(3),size):
            base = set(words)
            for j in indices:
                base &= {x ^ MASKS[j] for x in base}
            results["".join("XYZ"[j] for j in indices)] = sorted(f"{x:06b}" for x in base)
    return results


def check(arm, entrance, branch):
    rec = Record(arm,entrance)
    x,y,z = rec.delayed(branch)
    actual = rec.missing(x+y+z)
    assert actual == expected(entrance)
    assert actual != expected(1-entrance)
    bases = read_masks(actual)
    assert all(bool(v) == (k != "XYZ" or entrance == 1) for k,v in bases.items())
    single = set.intersection(*(set(bases[k]) for k in "XYZ"))
    assert single == set(bases["XYZ"])
    return dict(preparation=("earlier crosses","earlier doubles")[arm],
                entrance=entrance, first_side="BD"[branch], trials=[x,y,z],
                fixed_ones=sorted(n for n,b in rec.bits.items() if b),
                words_missing_at_setting=sorted(f"{v:06b}" for v in actual),
                starting_words_supporting_all_independent_flips=bases,
                words_supporting_all_three_separate_single_flips=sorted(single))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pilot", action="store_true")
    jobs = [(p,s,b) for p,s in ((0,0),(1,0),(1,1)) for b in (0,1)]
    if cli.parse_args().pilot:
        jobs = jobs[:1]
    print(json.dumps([check(*job) for job in jobs],indent=2,sort_keys=True))
