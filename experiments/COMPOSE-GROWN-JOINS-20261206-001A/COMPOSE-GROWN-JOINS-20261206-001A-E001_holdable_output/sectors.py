"""An exact original-input side index, independent of any successful join."""

from collections import defaultdict
from itertools import combinations, permutations, product
from pathlib import Path
import gzip
import json
from subprocess import check_output
import sys
from time import perf_counter

from population import J_PATH, J_SEAL, J_SHA, ROOT, known_sources, require, sha


sys.path.insert(0, str(ROOT / "research/CHANGING-READINGS-20261206-001K/independent"))
from cohorts import enumerate_lower


NAMES = tuple(range(27))
SIGNS = tuple(product((0, 1), repeat=2))
DESIGN = "1933b6ab2938b15b547cef64aaa4a4528d3089a6"
FAMILY = Path(__file__).resolve().parent
ART = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name


def held_pairs(roster):
    return {pair for knot in roster for pair in combinations(knot, 2)}


def literals(names, values):
    return tuple(zip(names, values, strict=True))


class Book:
    """Bit sets for each original letter across a complete allowed roster."""

    def __init__(self, stage):
        states = self.states = tuple(sorted(enumerate_lower(stage)))
        self.all = (1 << len(states)) - 1
        buffers = [bytearray((len(states)+7)//8) for _ in NAMES]
        for at, original in enumerate(states):
            octet, offset = divmod(at, 8)
            bit = 1 << offset
            while original:
                low = original & -original
                buffers[low.bit_length()-1][octet] |= bit
                original ^= low
        positive = tuple(int.from_bytes(values, "little") for values in buffers)
        self.polarity = tuple((self.all ^ col, col) for col in positive)

    def mask(self, pins=()):
        allowed = self.all
        for name, value in pins:
            allowed &= self.polarity[name][value]
            if not allowed:
                break
        return allowed

    def first(self, mask):
        return None if not mask else self.states[(mask & -mask).bit_length()-1]

    def describe(self, mask):
        first = self.first(mask)
        return {"count": mask.bit_count(), "witness": None if first is None else hex(first)}


class OriginalFrame:
    """Reuse the same intact and exact one-law-omitted original cohorts."""

    def __init__(self, base):
        self.base = tuple(map(tuple, base))
        require({name for law in base for name in law} == set(NAMES), "A source lower has a different original roster")
        self._books = {}
        self._stages = {None: self.base}
        self._held = {None: held_pairs(self.base)}
        self._owners = defaultdict(set)
        for i, law in enumerate(self.base):
            for name in law:
                self._owners[name].add(i)

    def roster(self, omit=None):
        if omit not in self._stages:
            self._stages[omit] = self.base[:omit] + self.base[omit+1:]
        return self._stages[omit]

    def book(self, omit=None):
        if omit not in self._books:
            self._books[omit] = Book(self.roster(omit))
        return self._books[omit]

    def support(self, pins, omit=None):
        book = self.book(omit)
        return book.describe(book.mask(tuple(pins)))

    def held(self, omit=None):
        if omit not in self._held:
            self._held[omit] = held_pairs(self.roster(omit))
        return self._held[omit]

    def eligible_lower(self, first, second):
        return tuple(sorted(self._owners[first] | self._owners[second]))


def numbered_cuts(frame, public, value, measured, hidden):
    own_pins = literals(public, value) + ((measured, 1), (hidden, 0))
    pair = tuple(sorted((measured, hidden)))
    choices = []
    for index in frame.eligible_lower(measured, hidden):
        side = frame.support(own_pins, index)
        if not side["count"]:
            continue
        knot = frame.base[index]
        choices.append({"index": index, "knot": knot, "first_input": side["witness"], "release_count": side["count"],
                        "retains_root_pair": pair in frame.held(index), "direct_same_public_pair": set(knot) == (set(public) | {hidden})})
    return choices


def width_five(frame):
    """Every width-five side sector; keep indirect as well as direct restores."""
    base = frame.book()
    by_sector = defaultdict(list)
    for pair in sorted(frame.held()):
        external = tuple(v for v in NAMES if v not in pair)
        for measured, hidden in permutations(pair):
            positive = base.mask(((measured, 1), (hidden, 1)))
            negative = base.mask(((measured, 1), (hidden, 0)))
            for public in combinations(external, 2):
                for value in SIGNS:
                    sector = base.mask(literals(public, value))
                    true = positive & sector
                    if not true or negative & sector:
                        continue
                    cuts = numbered_cuts(frame, public, value, measured, hidden)
                    by_sector[(public, value)].append({"measured": measured, "hidden": hidden, "root_pair": pair,
                                                       "own_intact": base.describe(true), "cuts": cuts})
    for public, value in sorted(by_sector):
        yield {"public_names": public, "public_word": "".join(map(str, value)), "missing_output_value": 0, "held_output_value": 1,
               "sides": sorted(by_sector[(public, value)], key=lambda row: (row["measured"], row["hidden"]))}


def minimal_wider(frame, cap):
    """Enumerate every live inclusion-minimal forcing set, up to the given width.

    If a viable context rules out the current violating model, it contains
    some still-available literal opposite that model. Branch over every such
    necessary alternative and cache each signed set once.
    """
    book = frame.book()
    for pair in sorted(frame.held()):
        for measured, hidden in permutations(pair):
            names = set(NAMES)-set(pair)
            good = book.mask(((measured, 1), (hidden, 1)))
            bad = book.mask(((measured, 1), (hidden, 0)))
            examined, answers = set(), set()

            def extend(lits, available, positive, negative):
                key = lits, available
                if not positive or key in examined:
                    return
                examined.add(key)
                if not negative:
                    if all(book.mask(tuple(pin for pin in lits if pin != gone)) & bad for gone in lits):
                        answers.add(lits)
                    return
                if len(lits) == cap:
                    return
                violating = book.first(negative)
                for name in sorted(available):
                    value = 1-((violating>>name) & 1)
                    slice_mask = book.polarity[name][value]
                    extend(tuple(sorted(lits+((name, value),))), available-{name}, positive & slice_mask, negative & slice_mask)

            extend((), frozenset(names), good, bad)
            yield {"measured": measured, "hidden": hidden, "root_pair": pair, "minimal_contexts": sorted(answers),
                   "explored_side_contexts": len(examined)}


def design():
    paths = ("research/COMPOSE-GROWN-JOINS-20261206-001/instrument.md", f"research/{FAMILY.parent.name}/preregistration.md")
    result = []
    for path in paths:
        raw = check_output(["git", "show", f"{DESIGN}:{path}"], cwd=ROOT)
        require((ROOT / path).read_bytes() == raw, "The sealed measurement or finite order changed")
        result.append({"seal": DESIGN, "path": path, "sha256": sha(raw)})
    return result


def issue(path, evidence, wall):
    raw = json.dumps({"evidence": evidence, "elapsed_s": wall}, separators=(",", ":"), allow_nan=False).encode()+b"\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(json.loads(gzip.decompress(path.read_bytes()))["evidence"] == json.loads(raw)["evidence"], "The sealed computation differs")
    else:
        temp = path.with_suffix(".tmp")
        temp.write_bytes(gzip.compress(raw, mtime=0))
        temp.replace(path)
    return {"path": str(path.relative_to(ROOT)), "sha256": sha(path.read_bytes())}


def side_frame(frame):
    rows = list(width_five(frame))
    members = [s for sec in rows for s in sec["sides"]]
    options = [c for s in members for c in s["cuts"]]
    return {"design": design(), "base": frame.base, "lower": {"seal": J_SEAL, "path": J_PATH, "sha256": J_SHA},
            "sectors": rows, "all_original_name_count": len(frame.book().states),
            "counts": {"public_signed_sectors": len(rows), "individual_sides": len(members), "lower_own_releases": len(options),
                       "paid_candidates_after_own_cut": sum(x["retains_root_pair"] for x in options),
                       "indirect_own_releases": sum(not x["direct_same_public_pair"] for x in options)},
            "lawful_close_grades": 0, "new_raw_draws": 0}


if __name__ == "__main__":
    started = perf_counter()
    base, _ = known_sources()
    evidence = side_frame(OriginalFrame(base))
    elapsed = perf_counter() - started
    print(json.dumps({"receipt": issue(ART / "side_sectors.json.gz", evidence, elapsed), "seconds": elapsed,
                      "counts": evidence["counts"]}, separators=(",", ":")))
