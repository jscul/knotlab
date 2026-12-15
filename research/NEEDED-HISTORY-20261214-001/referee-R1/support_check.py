"""Check kept-size certificates on the recorded draw using the earlier referee engine."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / "UNAIDED-CONTROL-20261214-001" / "referee-R1"
sys.path.insert(0, str(OLD))
from narrowing_census import draw_pair, narrow
from replay_tapes import State, fresh


def load_rows():
    folder = HERE.parent / "results"
    by_seed = defaultdict(list)
    hashes = {}
    for start in (1, 51, 101, 151):
        path = folder / f"needed_{start}_{start + 50}_1600.json"
        data = path.read_bytes()
        hashes[path.name] = sha256(data).hexdigest()
        for row in json.loads(data):
            assert start <= row["seed"] < start + 50
            by_seed[row["seed"]].append(row)
    return by_seed, hashes


def history(seed, stop):
    state = State.seed()
    rng = Random(seed)
    tape = [None]
    saved = {0: state.copy()}
    for t in range(1, stop + 1):
        x, y = draw_pair(rng, state, "first", t)
        issued = fresh(t)
        tape.append((x, y, issued))
        state.step(x, y, issued)
        if t % 32 == 0:
            saved[t] = state.copy()
    return tape, saved


def issuer(name):
    return (name - 9) // 6 + 1 if name >= 9 else 0


class Case:
    def __init__(self, row, tape, saved):
        self.row = row
        self.root = row["closure"]
        self.stop = row["t"]
        self.tape = tape
        self.saved = saved
        # A name belongs by issuance. Its two original payers decide each birth.
        issuers = {self.root}
        self.parents = {}
        for t in range(self.root + 1, self.stop + 1):
            x, y, _ = tape[t]
            inputs = {issuer(x), issuer(y)}
            if inputs <= issuers:
                self.parents[t] = inputs - {self.root}
                issuers.add(t)
        self.inside = frozenset(self.parents)
        assert len(self.inside) == row["inside"]
        self.forced = set()
        if self.stop in self.inside:
            self.forced.add(self.stop)
            for t in reversed(self.parents):
                if t in self.forced:
                    self.forced.update(self.parents[t])
        self.calls = 0

    def test(self, keep):
        self.calls += 1
        drop = self.inside - keep
        first_drop = min(drop, default=self.stop + 1)
        checkpoint = (first_drop - 1) // 32 * 32
        state = self.saved[checkpoint].copy()
        omitted = set()
        for t in range(checkpoint + 1, self.stop + 1):
            x, y, issued = self.tape[t]
            if t in drop or issuer(x) in omitted or issuer(y) in omitted:
                omitted.add(t)
            else:
                state.step(x, y, issued)
        assert not (keep & omitted)
        live = sum(1 << name for t in {*keep, self.root}
                   for name in self.tape[t][2] if state.part_of(name) is not None)
        return narrow(state, live)

    def candidates(self, must, max_size):
        """Generate each closed set once by adding optional births in time order."""
        ordered = [t for t in self.parents if t not in must]

        def grow(keep, start):
            yield keep
            if len(keep) < max_size:
                for index in range(start, len(ordered)):
                    t = ordered[index]
                    if self.parents[t] <= keep:
                        yield from grow(keep | {t}, index + 1)

        if len(must) <= max_size:
            yield from grow(set(must), 0)

    def resolved(self):
        row = self.row
        keep = set(row["kept"])
        size = row["needed"]
        assert len(keep) == size and keep <= self.inside and self.forced <= keep
        assert all(self.parents[t] <= keep for t in keep)
        assert self.test(keep)
        for small in self.candidates(self.forced, size - 1):
            assert not self.test(small), (row, sorted(small))
        return {"minimum": size, "forced": len(self.forced), "checks": self.calls}

    def censored(self, cap):
        # Withholding t also withholds its users. This is the largest legal
        # inside set that omits t. If it is wide then all its subsets are wide
        # by the commuting-birth and persistent-narrowing argument in the report.
        mandatory = set(self.forced)
        for t in self.parents:
            if t in mandatory:
                continue
            drop = {t}
            for j, parents in self.parents.items():
                if drop & parents:
                    drop.add(j)
            if not self.test(self.inside - drop):
                mandatory.add(t)
        assert all(self.parents[t] <= mandatory for t in mandatory)
        for size in range(len(mandatory), len(self.inside) + 1):
            for keep in self.candidates(mandatory, size):
                if len(keep) != size:
                    continue
                if self.test(keep):
                    return {"minimum": size, "kept": sorted(keep),
                            "mandatory": sorted(mandatory), "checks": self.calls}
                if self.calls >= cap:
                    return {"lower_bound": size, "mandatory": sorted(mandatory), "checks": self.calls}
        raise AssertionError("the full kept set must narrow")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("resolved", "censored"))
    parser.add_argument("--seeds", type=int, nargs="+")
    parser.add_argument("--budget", type=int, default=600)
    args = parser.parse_args()
    start = perf_counter()
    by_seed, hashes = load_rows()
    results = []
    for seed in args.seeds or sorted(by_seed):
        rows = [r for r in by_seed[seed] if not r["spent_parent"]
                and (r["needed"] is None) == (args.mode == "censored")]
        if not rows:
            continue
        tape, saved = history(seed, max(r["t"] for r in rows))
        for row in rows:
            case = Case(row, tape, saved)
            result = case.censored(args.budget) if args.mode == "censored" else case.resolved()
            results.append({**{k: row[k] for k in ("seed", "t", "closure", "inside")}, **result})
    print(json.dumps({"source_sha256": hashes, "mode": args.mode, "results": results,
                      "replays": sum(r["checks"] for r in results), "seconds": perf_counter() - start}, indent=1))


if __name__ == "__main__":
    main()
